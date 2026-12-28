"""The render dispatcher: one ``render.call.v2`` from accept to a settled ``render.result.v2``, and one session from
open to close.

The engine's HTTP face (``service.py``) hands a validated ``RenderCall`` and its ``Tenant`` to ``submit`` and reads the
answer back through ``view``, ``wait`` and ``cancel``. Everything between is here: the idempotency index, admission,
the warm-worker choice, minting the worker's call (input links and output slots, never before dispatch), the tier's
submit and poll, reading ``result.json`` from staging, settling the record, the retention rule. The dispatcher decides
nothing about the op: the op table is the routing and the worker's contract; the tier runs the worker; staging holds
the bytes. Each call carries its own links. The caller decides where to file the outputs.

Public API:

- ``Dispatcher(tiers, staging, ledger, ops, *, tenants, images, max_workers=MACHINES, reserved=None, clock,
  poll_interval_s, library=None, worlds=None, carries=image_carries_of)``: ``ops`` is the host's op table
  (``ops.build_table`` of the packs it names); ``carries(image name)`` is what that image carries (the hosted images'
  MANIFEST.json rows by default; a local engine's own ``IMAGE.json``), read wherever a call's command is built; ``reserved`` is the host's ``() -> {priority: units}``, how many units each priority keeps from lower ones
  right now (none reserves nothing); ``submit(tenant, call) -> call_id`` (a new or reattached call;
  ``IDEMPOTENCY_CONFLICT`` for a changed body under a known key; a call with no unit free waits in line, ``queued``; ``CapacityRefusal`` for a
  GPU call with no free node or a tenant at its cap), ``can_start(tenant, priority,
  op)``, ``free(priority)`` (the units a call of that priority could take now), ``prepare_worker(tenant, op, tag,
  image_id)`` (a ``tree`` op's warm worker made ahead of the call, while
  its caller mints the call's links), ``record(call_id)``, ``await view(call_id)`` (the record with fresh output links), ``await wait(call_id,
  seconds)`` (capped at 180), ``await cancel(call_id)`` (returns the record at once; idempotent; a settled call's held
  worker is deleted now),
  ``owner(call_id)`` and ``session_owner(session_id)`` (the ``(tenant, scope)`` it belongs to: the scope it was made
  in, ``upload_scope``, a session call's its session's, frozen on the call when it is accepted and kept on its ledger
  row, so it outlives the session; a row whose scope cannot be read is not restored and found in no scope), ``await cancel_tag(tenant, scope, tag)``, ``list(tenant,
  scope, tag, open_only)``, ``accepted(tenant, scope, key)`` and
  ``accepted_session(tenant, scope, key)`` (the request a key already names in that scope, or None: idempotency keys
  are kept per tenant and scope, so a key reused in another scope names nothing), ``open_session(tenant, request)``,
  ``session_call(tenant, session_id, call)``, ``await close_session(session_id)``, ``session(session_id)``,
  ``sessions(tenant, scope, tag)``, ``await drop_idle(tenant, tag)`` (delete the idle warm workers for the tag),
  ``resume()`` (fold the ledger after a restart; on the loop), ``load()`` (``/health``'s capacity fields).
- ``CapacityRefusal(code, message, *, retry_after_s, running, capacity)``: the 503 of ``RENDER_CAPACITY_FULL`` (a
  GPU call or GPU session open, ``can_start``) and ``RENDER_TENANT_BUSY``; the route answers it with ``Retry-After``.
- ``LedgerFiles(directory, segment_bytes, *, commit_s=None)``: where the ledger's rows live, shared by the gateway's own
  writes and the engine's: one ``receipts.jsonl``, or segments in generations for a bucket mounted as files; with
  ``commit_s`` its rows are written in groups by one committer thread, and acts wait for their rows (``durable``,
  ``wait``, ``settled``, ``flush``) instead of the append (its class docstring). ``AfterLedger(files, ...)``: a thread
  pool whose every task waits for the rows appended before it was submitted.
- ``Ledger(directory, kinds, *, scrub, clock, files)``: the engine's append-only ``receipts.jsonl`` discipline (one JSON row
  per line, ``at`` stamped, on disk before anything acts on it) for the kinds it is given (``{kind: the field naming its
  record}``); ``append(row)`` and ``append_many(rows)`` (one fsync, or one queued group); ``load()`` folds them by that field, last row's
  fields winning; ``compact(keep)`` rewrites the file atomically with one folded row for each kept record of the kinds
  ``keep`` names, dropping their other records, and every other row unchanged. The engine's kinds are
  ``ENGINE_KINDS``: ``render_call``, ``worker``, ``batch_job``, ``render_session``. The file is only read as a stream,
  a line at a time; a start reads it once (``preload``: the gateway's loaders, the engine's fold and the rows a
  compaction copies, in one pass).

Group admission. A session on a group member's world opens with its group's ``admission`` (``open_session``'s
``admission``, which the service reads from ``world.Worlds.admission`` off the loop, 30 s per world): a closed group is
refused ``GROUP_CLOSED``; a member over the group's ``per_minute`` (``ADMISSION_WINDOW_S``) or ``max_in_flight`` (this
dispatcher's own open sessions of the group) is accepted ``starting`` and waits (``_admit``), its members in the order
they opened, before it takes a slot or a unit, its ``waiting`` ``GROUP_ADMISSION`` with ``expected_wait_s``; a hold
outlasting ``LINE_MAX_S`` ends it ``RENDER_CAPACITY_FULL``. The group's declared ``priority`` is its members' priority
where the key may use it. Memory only, like the session: a restart closes open sessions anyway.

Retention. A terminal call (with its items), a closed session, and a deleted worker or job are kept ``RETAIN_S`` (two
days: the day its staging outputs live, and a day's margin for a caller to read its answer or repeat its key) after
they ended, and then forgotten: ``resume`` drops them and compacts the ledger, and a running engine drops them from
memory hourly. A key repeated after that is a new call. Until then a finished call keeps everything a caller, its
receipt or its money reads (request, state, outputs, items, meters, error, handle, key) but not what only a running call
needs: its worker call, its grants but the output blobs and held files, and the worker's copied image report but the
image's identity (``finished_row``): on the ledger from its settle row and its resume, in memory ``THIN_AFTER_S`` after
it ended. Memory, the ledger and every scan of them are therefore bounded
by the work of the last two days.

Admission. ``max_workers`` caps the number of worker units the dispatcher can grant. A call can hold one or
more units depending on its items and the operation's seats per worker. A session holds a unit for its lifetime.
With several gateways ``max_workers`` is the fleet they share: each counts, beside its own units, the CPU units the
other gateways' open work holds as their ledgers last said (``_peer_units``, read every ``PEER_REFRESH_S``), but only
for work whose lease its gateway still holds, so a stopped gateway's rows free their units once its leases lapse.
The tier may report fewer units than the configured cap. The GPU tier accounts for its allocated nodes separately.
The host supplies a priority reserve through ``reserved()``. The dispatcher reads it before each admission and
preserves unused higher-priority reserves. A tenant's ``max_running`` caps its units, sessions and queued calls.

The line. An ACA call, plain or with items, that cannot have a unit now is accepted with none: it stays
``queued`` and waits in the engine's line, and its record's ``waiting`` says so in plain words
(``RENDER_MACHINES_BUSY``, how many jobs are ahead of it, ``ahead``). It starts the moment it is the first in line that
a unit can be granted to. The line is ordered by priority, highest first (the tiers: ``high`` customer, ``normal``
interactive, ``low`` batch, ``training`` the preemptible training batch (Training); a higher tier passes lower tiers' waiting work, never running work); then fair queueing:
the job whose tenant holds the fewest units now, then whose group holds the fewest (a session host's ``group``), then
whose tenant and scope (``_scope``) hold the fewest; then the call that itself holds the fewest units; then arrival.
Every job in line says ``expected_wait_s`` (``_expected_wait``: its place times the measured mean time a holder keeps
its units, ``_unit_s``, over its tier's machines; null until one holder has freed). A call with ``limits.deadline_s``
whose measured wait is longer is refused at submit, ``RENDER_DEADLINE_UNREACHABLE`` (``_refuse_unreachable``), and
one still in line when its deadline passes fails ``RENDER_DEADLINE_PASSED``. So a queued call
of a workspace whose batch holds machines takes the next freed one before that batch takes another. A running call with
items waiting for another unit stands in the same order, so a burst never takes every freed unit ahead of a call that
has none. A plain shared call in line takes a seat that frees on its scope's busy machine at once (``_line_seat``, no
unit of its own, as at its submit). Fair share: while a call of another tenant and scope that could take a unit (its
tenant under its ``max_running``) waits in line, no tenant and scope takes a unit that would make it hold more than its
priority's machines less one (``MACHINES`` - 1 when nothing is reserved), and a call with items that already holds more
gives one back as an item ends (a shared call the first of its machines to empty, ``_share_machines``), so one workspace's burst or
bench leaves a machine for another waiting call. When a call of the same tenant and scope waits without a unit
at the same or higher priority, a batch holding more than one unit gives one back as an item ends (``_yields``).
It keeps at least one and can take more in normal queue order once the newcomer runs. While a reserve is held a ``low`` batch may give a
unit back to a queued call of its own workspace that the reserve then keeps from starting: the freed machine waits
for the higher priority, which is what the reserve is for, and that call's ``waiting`` says its own batch gives it a
machine.
Training (map part 5 decision 5, 12 Dec 2026). ``training`` (``protocol.TRAINING``) is the preemptible batch for
training, the lowest priority, so every other priority's waiting work passes it in the line; only a key that lists it
may use it, and it is never a default. Its own ceiling (``training_usd_h``, the deploy's ``RENDER_GCE_TRAINING_USD_H``)
bounds the machine dollars an hour its calls and session hosts hold at once, each unit priced at its op's machine at
Spot (``unit_usd_h``): a unit past it is ``RENDER_CAPACITY_FULL``, so a queued training call waits in line for a
training unit to free; with no prices (Azure) nothing bounds it but C. A training call's own worker asks for Spot only
(worker label ``provisioning: spot``, ``gce.GceGroup._places``), and a reclaimed one is taken over on Spot again however
often Google takes it back, never on demand. It takes no idle machine of its workspace (one may be an earlier call's
on-demand last attempt), so each training call makes its own Spot machine; a session host follows the tier's own order.
Warm spares (map part 5 #22, 12 Dec 2026). Each non-GPU unit granted asks the CPU tier's ``keep_spares`` (at most every
``SPARES_EVERY_S``) with the units C still has free; a tier that keeps none ignores it (``tiers/gce.py``, How many).
The express rule. A call whose finished items (succeeded or failed, worker start to finish) average more than ``EXPRESS_PIECE_S``
(120 s) is long; with none finished it is not (each run on one clock, the worker's start and finish when it
reported both; a failed item that never ran counts near zero; GPU calls are never long). A long call takes a unit through the line only when at least one
machine of the pool its priority may use (``C`` less the higher priorities' unused reserves, less every unit held)
stays free after it (``_express_holds``), except that a long call holding no unit may always take one, so every
batch progresses. As a long call's piece ends while no machine of its pool is free, it gives that unit back
(``_yields``) and keeps at least one. It never takes a machine from a running piece, and plain calls and calls not
known to be long may take the last machine. A long batch may take its first machine when only one unit is
available to its priority. The rule is off at ``EXPRESS_BELOW`` (6) machines or more. A held-back long batch
reports the reason in ``waiting`` only while exactly one machine of its pool is free
(``_express_waits``), and it still stands in the line, so others' ``ahead`` counts it.
Why a call waited (21 Dec 2026). The ledger kept only a call's final row, so a study of 19-21 Dec could not say why
172 pieces waited over 30 s while machines were free. Each serve of the line now notes, for every call still in it,
why it took no unit (``_line_hold``, one of ``HOLD_REASONS``: ``AZURE_BACKOFF``, ``POOL_FULL``, ``RENDER_TENANT_BUSY``,
another ``REFUSED``, ``FAIR_SHARE``, ``EXPRESS``, ``AHEAD_IN_LINE``), and the seconds until the next serve go to that
reason; a call that leaves the line (a unit, a seat, its settle) closes its last one. Its rows carry the totals as
``held`` (seconds by reason, left out when it never waited); they are kept in memory only, so a restart starts them
again. A batch stands in line for each further unit, so its ``held`` is the time it waited for at least one more. Every unit or seat the line gives wakes everyone waiting on room. A queued call is cancelled at once; its ledger row is written at accept, so a restart puts it back in line with
its place (its arrival and ``line.since``) and never starts it twice; ``wait`` and ``view`` return it with its
``waiting``; a repeat of its key is answered before admission and returns it. A call still in line ``LINE_MAX_S`` (one
hour, in ``protocol``, so callers sign links that outlive it) after it was accepted settles failed
``RENDER_CAPACITY_FULL``. A session's new host waits in the same line (Hosts and slots). Only these are still refused
with a retry time and never queued: a GPU call or GPU session open (no free node), ``RENDER_TENANT_BUSY``, and
``can_start`` (the check that a call could start now). ``refused_last_5m`` counts those refusals only. An idle worker (a warm worker, a warm state or an idle
machine) holds no unit; idle ones are deleted when ACA units run short, idle machines first, then states, then warm
workers, oldest first in each, and no tenant keeps more than four warm workers. Idle warm states are the first thing
released for a job in line, when that takes a delete off a create's path: after the line was served, if a call waiting
in line for its first unit is refused by the pool itself (``RENDER_CAPACITY_FULL``, not its tenant's cap or fair share)
and the ACA units held plus the idle workers alive reach ``C``, idle states are deleted at once, oldest first, until they
no longer reach ``C`` (``_release_idle_states``; a state that a call granted its unit or waiting in line, or the next
item of such a call, will take is kept for it). A state holds one of Azure's machines and no unit, so an idle one never
makes another caller wait for a unit; this only spares the next create the delete ``_trim_warm`` would otherwise make
first. A call blocked by its own tenant's cap, a running batch standing in line for more units (whatever holds it:
the pool, its tenant's cap, or the express rule keeping the unit that frees next for a short job), releases nothing.

Warm workers. A ``tree`` op's worker is kept after its call with the set of files it holds (the call's inputs with
its outputs applied, ``name -> sha256``). A new ``tree`` call of the same tenant, tag, image and class takes the idle
warm worker that already holds the most of its input bytes, if that is at least half of them; otherwise it gets a new
worker. The tag partitions warm workers within the tenant. The worker deletes stray files and
hash-checks every input, so a wrong or missing match costs time and never changes a result. The sets live in memory
only: after a restart ``resume`` adopts each open tree call's worker as busy (its settle then keeps or deletes it) and
deletes every render worker no open call, session or hold names. Idle workers are trimmed for ``C`` only when a new box
is about to be made; a call that takes an idle worker adds none.

Warm states. An op row with ``warm`` (``blender.render``'s scene, the ML rows' models) keeps what it loaded between
calls without the caller opening a session. A call of such a row (no session, no hold, on ACA, ``limits.keep_warm_s``
over 0, and for a scene its ``blend`` the first ``.blend`` it lists), plain or each of its items, runs on
a state: a session worker
(``worker/session_server.py``) the engine opens and holds itself, keyed (``_state_for``) by the tenant, the call's
``scope`` (its ``tag`` when it names no scope), the session family, the image, the class and, for a scene, the sha256 of every input
but its script. An idle state
of the same key is taken first, after one read that its server still answers ready; otherwise a new one is opened
with the call's inputs (a scene) or none (models), loaded, and the call delivered to it. The call's params are the
row's ``warm`` of its params (a scene patch, undone after the render; a model call's own params and inputs, in a
scratch folder emptied before each call), so no call changes what the next one sees. A scene call with a ``script``
(8 Dec 2026) brings that one file as its input: the state's Blender runs it on the loaded scene before the patch, as a
one-shot render does, then loads the file again, and the state ends itself (cleanly, so the next call opens another
without a ``fallback``) after ``session_blender.RECYCLE_CALLS`` scripted calls, past ``RECYCLE_GROWTH_BYTES`` of
memory growth, or when a script changed a project file (``worker/session_blender.py``, Scripts). A state is shared
only by its tenant's calls in one scope, who could already run any script on their own scene. A state is kept after its call settles until the latest moment any of its calls asked for: each call's
``limits.keep_warm_s`` (``protocol.KEEP_WARM_S`` = 15 s unless the call sets 0 to ``KEEP_WARM_MAX_S`` = 900 s; 0 makes
and keeps no state for that call, which runs on a one-use worker and says ``warm.keep_warm_s`` 0). A state kept past
``STATE_HEARTBEAT_S`` is read that often while idle, which keeps its sandbox from its 300 s suspend, and its server
exits ``STATE_SERVER_IDLE_S`` (past the longest keep) after its last call should the engine's delete not come; at most
``STATE_IDLE_MAX`` idle states per tenant and scope, and, like any idle warm worker, it holds no unit, it is deleted
when ``C`` runs short, and it is the first thing released for a job in line that the pool itself refuses (Admission).
Items: a call with items on a warm row (``_keeps_states``: for a scene, its first ``.blend`` the one it renders; for a shared ML row this replaces its seats on shared machines) runs each item
through a state of its key, one state for each unit the call holds and the items dealt across them in order as units
free, so a split frame range loads its scene, and an ML batch its models, once a machine rather than once an item.
Between two items a state stays with its call (parked: ``busy`` is the call's id, so no other call can take it and it
is never idle) while an item of the call still waits and has no parked state of its own yet; a state no waiting item
will take goes idle at once, and the rest go idle for their keep when the call settles. A call never holds more parked
states and running items than units: a unit it gives back to the line (fair share) takes a parked state with it, and an
item that needs a box of its own (another scene, or a fallback worker), or that took an idle or new state, deletes one
first (``_trim_parked``). The units such a call asks for are the ones it asked for before states: one an item on a one-use
row (a split frame range), and on a shared ML row the machines its open items fit on at the row's seats
(``_units_wanted``, ceil(items / seats)), one state on each. So it never asks for more machines than before; it keeps
the same spread, loads once a machine instead of once an item, and on the shared ML rows runs one item at a time on a
machine where two seats ran side by side, trading that second seat for the reload (about 10 to 12 s) each item paid.
A state that will not open on Azure sends its item to a one-use worker, as a ``blender.render`` item always ran; the
shared path's shrink to fewer machines after ``MACHINE_CREATE_TRIES`` refusals does not apply to these items. The
call's own ``warm`` sums its items' (``loads``, ``reused``, ``load_s``, ``saved_s``, the latest ``expires_at``); with
``keep_warm_s`` 0 it says ``key`` None and ``keep_warm_s`` 0, as each item does. A state whose call failed, was cancelled
or lost its worker is deleted, never reused; a state
that will not take a call is deleted and the call opens a fresh one; a state that will not open sends the call to a
one-use worker as before. Either fallback is named in the result's ``warm.fallback``. The call's meters are its own
work (on a reused state, from its delivery; the call that opened the state also pays the open and the load); the
seconds a state sat idle are the engine's own number, on its ``worker`` ledger row (``state.idle_s``), billed to no
call. The states live in memory: after a restart a call still running on one settles and deletes its worker.

Attempts. A call (and each item) has up to ``MAX_ATTEMPTS`` (2) attempts, one when it brings its own slots (they can
be written once; its caller sends the next under ``:a2``) or runs in a session. A GPU attempt that is preempted, and an
attempt whose worker is lost (no poll answered and no ``result.json`` left; 21 Nov 2026: a deleted sandbox failed its
call ``WORKER_LOST`` on attempt 1 and no attempt 2 ran), goes to the next attempt (``_leave_lost``): the lost box is
cancelled and deleted, never reused, the next attempt's worker has its own name (``-a2``), and it writes only to the
staging slots and result slot minted for that attempt, so nothing the lost attempt wrote is read and no caller's slot
is written twice. A worker lost on the last attempt settles ``WORKER_LOST``; a call resumed after a restart polls its
attempt to its end with no further one, unless its machine is reclaimed (below).

Takeover (11 Dec 2026: Spot machines need a way to be taken over). A machine the provider
takes back mid-call (a Google Spot CPU or L4 machine preempted) is noticed by the tier within one alive check, about
15 s, from Google's own word (``tiers/gce.py`` ``GceBox.reclaim_signal``: the zone's ``compute.instances.preempted``
operation on it, else a Spot machine Google lists stopping or no more that this process never deleted), and the
attempt ends ``reclaimed`` (``_poll_loop``, the one owner of this transition). A ``result.json`` the worker left first
is still its outcome. Otherwise the attempt is recorded on the call (``RenderResult.attempts``: attempt, ``outcome``
``reclaimed`` or ``lost``, the provider's ``signal``, worker, sandbox id, provisioning, its start and end,
``charged: false``), its machine leaves the warm set as a lost one does (``_leave_lost``), and the next attempt runs
the call's frozen request (inputs by signed link and hash) on a new machine under the same call id, its own slots and
its own worker name. Reclaims take a call to at most ``RECLAIM_ATTEMPTS`` (3) attempts; a lost attempt still only
reaches ``MAX_ATTEMPTS``. The attempt after the first reclaim asks for Spot first again, on demand allowed as on every
create; after ``RECLAIMS_TO_ON_DEMAND`` (2) reclaims the last attempt asks only for an on-demand machine (worker label
``provisioning: standard``) and takes no idle machine, so a call cannot be taken back in a loop. The call bills once:
its meters are its last attempt's, and a reclaimed attempt's machine time is only on that machine's ``worker`` row. A
call with its own slots or in a session still has one attempt and settles ``WORKER_LOST``, its attempt row saying it
was reclaimed. A resumed call whose machine is reclaimed is taken over the same way. So is a running call or item a
restart finds on a machine that is gone (``_settle_gone``): the restart check marks it, its resumed run notes the
attempt ``lost`` with why (``machine deleted before the restart`` or ``machine not listed at the restart``) and takes
it over on a new machine under the lost rule (``MAX_ATTEMPTS``). It still settles ``WORKER_LOST`` only where no next
attempt can run: its own slots or a session, its attempts spent, a cancel asked, no handle recorded, or its wall
already passed. A Spot stockout is no reclaim: it waits in the line as before.

Batching. A call with ``items`` (or a frame range longer than ``protocol.FRAME_CHUNK``) has one child call per item,
each with its own slots and outputs; one item's failure never fails its siblings, and the call settles when every
item has; cancel, the wall and the attempt rules are each item's own. A warm row's items run on warm states (Warm
states, above). A shared op's items (``ops.shares``: one-use, ACA, more than one seat, no hold, not on states) run on
the call's machines (Machines, below). Any other CPU op's child runs on its own worker, over the units the call holds;
a plain call of a one-seat row runs alone on a machine its scope may use again (``ops.reuses``, Machines). On GPU the children run as Batch jobs of the call's own, one task an item
over the call's units in nodes, so a node that finishes an item takes the next without booting again: one boot a
node, never one an item (``_run_gpu_items``). Session calls with items run one after another in the session. A CPU
call that was granted fewer units than items (the rest of ``C`` was taken) takes one more unit each time one frees,
until it holds one per item. While any item is not yet on a machine, the open call's record says why in ``waiting``
``{code, message, items, running, waiting, starting, since}``: ``WORKER_STARTING`` while Azure is still starting
machines for the call, ``RENDER_MACHINES_BUSY`` while no machine is coming (a shared op's items wait for a seat to
free; any other op's for a unit).

Side pool. A host may give the engine a second pool of small machines (``side``; Cloudflare's, ``tiers/cloudflare.py``),
off unless the deploy names how many may run at once. A plain call that fits it (``_side_room``: no hold, world, session
or warm state, a CPU op whose declared share and inputs fit the pool's machine and whose image proved it) starts there
first while it has a machine free, on a machine of its own, holding no unit, so it never counts against ``C``. A start
the pool refuses made nothing: the call takes its usual place in the line and runs on the usual machines, and the pool
rests. After a start whose outcome is unknown, or one that failed once its machine was up, the pool rests too and the call
goes on on the usual machines as after a lost attempt (``_side_start_failed``). A film's
steps, and sessions never go there. An item of a shared CPU batch (``_assign_side_items``) may go there too when it fits
the pool's machine and cap; if its attempt there fails or is refused, it returns to its parent call's Azure seats
(``_rejoin_parent_or_line``). A caller's own script (``light.MEASURED_OPS``) declares a whole
machine, so it goes there only once the same file has run for the same caller (tenant and scope) and was measured small each time
(``_scripts``, 25 Dec 2026). An attempt there that is lost, taken back or does not succeed, for whatever reason,
is recorded on the call and never charged, since the small machine may be the cause; the call stands
in line in its old place, its hour there counted from then, and goes on on the usual machines with their full number of
attempts, each under slots of its own. A restart changes none of this. A script that ended so never goes there again.

Machines. A shared op's call runs on machines it holds, never one machine an item. For a call with items, the
machines it needs are decided from seats before any is asked for, ceil(open items / ``seats``) and never more than
the units it holds, and all of them are asked for at the same instant in the background (``tier.prepare``), an idle
machine of the same tenant, scope, image and class (below) taken first. An item takes a seat on the least loaded
machine of its call that is up (then the oldest), up to the op's ``seats``, as soon as one is up: no machine beyond
those is coming, so nothing waits for one (11-13: four machines were started for eight encodes that fit on two,
and the items waited for them). On Azure a one-seat row's batch does the same (``_uses_lazy_maker``). When an item ends, its
machine takes the call's next waiting item at once, so a machine is never deleted and made again while its call has
items waiting. Once no item waits, creates Azure is still refusing are given up (``prepare``'s ``stop``), and a
machine that arrives, or frees, with no item waiting leaves the call at once. A plain call of a shared op first takes an
up, idle machine of its tenant, scope, image and class, whatever op it last ran, with a unit of its own, claimed at its
submit (idle first, 17 Nov 2026: a burst's second wave of four encodes shared one busy machine's seats while the two
machines its frame reads had left sat idle); when there is none, or its unit is refused, it takes a free
seat on a machine already running, or still starting for, plain calls of the same op, tenant and scope (``_busy_seat``,
up to the op's ``seats``; on a starting machine it waits for it to be up, ``_machine_up``; it then holds no unit, 14 Nov 2026: twelve separate calls of one workspace ran two at a time on two
machines of four seats), else an idle machine of its tenant and scope, or makes its own. The calls on one such machine
share its one unit: when the call holding it leaves while others still run, the hold and the unit pass to one of them
(``_leave_machine``), and the machine goes idle only when its last call leaves. A machine is shared only by one call's
items, or by plain calls of one op, while busy, and afterwards only by its tenant's next calls of the same ``scope``
(the call's ``tag`` when it names no scope), so it never crosses tenants or scopes; each call has its own folder on it, its inputs
come from the machine's store by sha256, hash-checked on every use (``render_worker.py``), and a cancel stops only the
cancelled call's processes. When its call settles a machine stays idle ``MACHINE_IDLE_S`` for that tenant and scope's
next shared call (with or without items), whether or not another call of that scope still runs, then is deleted (21 Nov
2026: an agent's sequential calls of one scope, each sent seconds after the last settled, got a new machine and paid
its create and the 3 s egress probe every time, since the machine had been deleted the moment its scope ran nothing
else): it holds no unit and is billed to no call (its idle seconds
and calls are on its ``worker`` ledger row, ``machine``), at most ``MACHINE_IDLE_MAX`` idle per tenant and scope, and
it is the first thing deleted when Azure refuses any caller a create (one idle machine, else one idle state, at a time while refusals go on; never a tree op's warm worker; and a
machine that frees within ``REFUSED_RECENT_S`` of a refusal is deleted, not kept) or when ``C`` runs short. A machine
a call in line could run on is not deleted for a refusal, nor when a batch gives it up for the line: the first such call
granted a unit takes it in that same step (``_claim_idle``, 21 Dec 2026), and it goes only when ``C`` needs its room for
another scope's call. The
sandbox's own 300 s suspend and 300 s auto-delete are the backstop for an engine that restarted or scaled to zero.
Provider capacity refusals. A create the tier refuses for capacity
or rate (``tiers.base.CreateRefused``, given up by the tier at once) is never a job failure and counts no attempt. A
plain call gives its unit back and stands in line again with its arrival, so the line's order keeps its place and
``LINE_MAX_S`` still counts from its accept; an item gives its call's unit back and waits for one as its siblings do
(``LINE_MAX_S`` from its first refusal); a shared call's machine counts no create failure. Each asks again only after
``AZURE_FULL_RETRY_S`` (15, 30, then every 60 s while refusals go on; several refusals of one call at once count as one),
and for ``AZURE_FULL_FRESH_S`` (60 s) after any such refusal the pool counts one machine fewer, so a freed unit does not
ask Azure straight away for the machine it just refused; this backoff does not reduce ``high``-priority capacity. Its
``waiting`` says the render machines are busy (``RENDER_MACHINES_BUSY``); only ``LINE_MAX_S`` ends it,
``RENDER_CAPACITY_FULL``, naming Azure's last refusal so a quota that never clears is not hidden. An item's or a shared
call's first refusal is on its ledger row (``full_since``), so a restart keeps its hour. A backing-off shared call
still takes an idle machine of its own (no create). A session's open refused so is asked twice more, 15 s and 30 s
later (``SESSION_FULL_TRIES``), then ends ``RENDER_CAPACITY_FULL``; on ACA that is the create of the session's host,
which ends every session waiting on it.
Machines are a third kind of idle worker beside ``tree`` warm workers and warm states because their key differs: a
warm worker is matched by the input bytes it holds and the run's tag, a state by the exact thing it loaded; a machine
holds nothing a call depends on, so any shared call of the tenant and scope may take it. They share one set
(``_warm``), its trim, its sweep and its ledger rows. After a restart ``resume`` adopts every machine an open item or
plain call names (by its handle, or by its recorded machine when it had not started), held by the plain call whose row
holds its unit, and the sweep deletes the rest.

Meters. The ledger records machine utilization and compute as a share of caller wait time. Every ACA machine's
``worker`` ledger row, written when the engine deletes it, carries
``usage {sandbox_id, cores, on_s, busy_core_s}``: its cores, the seconds from its create to its delete, and the CPU
seconds its calls measured (their ``cpu_s``, from the worker's children rusage). A big VM is paid from the moment it is
asked for, so its start is in ``on_s`` and named beside it (``start_s``), and one that never took a call has a row of
its own (``unused``, why). A warm state's resident process
outlives its calls, so no call measures it: its ``busy_core_s`` is its machine's processor seconds read as its last call
ended, its load included. For any window, utilization = the
sum of ``busy_core_s`` over the sum of ``cores x on_s`` of the machines that ended in it; ``load()`` (``/health``)
reports it for the last ``UTILIZATION_WINDOW_S``. Per job: a settled call's ``meters`` add ``op_s``, ``cores``
(``cpu_s / op_s``), ``machine_share`` (``cores`` over those of the machine it ran on), ``held_cores`` and ``core_share`` (the
cores its seat sets aside, and how much of them it used), ``memory_peak_gib`` and ``cores_peak`` (the most at once, over ten seconds) where the machine could say, ``compute_s`` (the seconds at least one of its
ops ran), ``wait_s`` (accept to settle in the engine) and ``compute_share_of_wall`` (``compute_s / wait_s``). They pull
against each other when calls share cores, so both are shown side by side.

Joining. A long page capture (``protocol.split_items``: ``web.capture`` over 900 frames) is a call whose items are its
parts, each writing its frame range to staging. When every part has succeeded, one more child, ``<call_id>-join``,
runs the op's ``join`` row (``web.capture.join``) over one of the units the call holds, with the page's inputs and
each part's output as ``parts/000.mp4`` on, and writes the call's one output to the call's own slots or staging. The
call settles as its join does, with the join's outputs as its own; its meters sum the parts' and the join's. A failed
part fails the call ``ITEMS_FAILED`` and no join runs; a cancel before the join settles the call ``cancelled`` even when
every part had finished (the parts are no output of their own), and a cancel during it cancels the join. After a
restart the join is found by its ledger row (``joins``) and continued, never run twice.

Sessions. A session is a lease on one worker that keeps a scene or an ML op's models loaded: it opens, loads its
inputs (a scene) or its models once, takes one call at a time (``SESSION_BUSY`` while one runs; a model session's
call stages its own inputs), and ends on ``close``, after ``idle_s`` with no call, or at ``max_s``. It bills per
second held (``meters.held_s``). Nothing about a session is needed to reproduce a result.

Hosts and slots (design note 24, slice 6b). On ACA every session is a slot on a host: a machine (``_Host``, named
``host-<id of the session that asked for it>``) that runs only slots of one tenant and one session scope
(``_session_scope``: the caller's scope, else its tag) on one image and class. The host, not the session, holds the
unit, so a tenant's ``max_running`` and the reserves count hosts. Its budget is its class's memory less
``HOST_RESERVE_GIB``; a slot reserves ``limits.memory_gib`` when sent, else ``BLENDER_SESSION_DEFAULT_MEMORY_GIB`` (6) for
a ``blender`` session and the whole budget for any other, which is then alone on its host, and a host takes at most ``SLOTS_MAX`` whose reserves fit (no overcommit). A new
session takes the fullest host of its key that is starting or up, not draining (older than ``STATE_MAX_S``, a slot's
start or end failed, a slot was lost, a slot read no fence) and not quiet (a ready slot's last read unanswered), with a
free index and the memory, ties to the oldest; else a new host through ``_grant``. When the pool has no unit for it
(``RENDER_CAPACITY_FULL``), or calls or hosts already wait in line, the new host waits in the engine's line as a call
does (21 Nov 2026: a session open was refused 503 while calls waited in line): in the line's order, under the same
fair share, up to ``LINE_MAX_S``, its session ``starting`` meanwhile; sessions of its key opened while it waits share
it. Its unit starts its create, and its sessions' lives (``max_s``, the load deadline, ``held_s``, ``expires_at``)
start then; a session closed in line held nothing, and one still in line after ``LINE_MAX_S`` ends failed
``RENDER_CAPACITY_FULL`` with nothing made. A GPU session with no free node and a tenant at its ``max_running`` are
still refused. A restart closes a session waiting in line like any open session. The host's one
create (``_make_host``: ``prepare``, refused creates asked again as above) is awaited by every session placed on it;
the first slot to open reads the host's fence, and a host whose slot cannot be held to its memory keeps that one slot
(the others are placed again); a tier that declares ``holds_slots`` false (``tiers/base.py``: the local tier) starts each
host for one session, and ``load()``'s ``shared_hosts`` says each tier's value. A slot ends as its session ends; its index and reserve are released only once the tier
proved the slot gone (else the host drains and keeps them). A slot killed at its limit ends only its session
(``SLOT_OUT_OF_MEMORY``). The first slot read ``lost`` loses the host: every session on it ends ``SESSION_LOST`` then,
and the machine is deleted. A host with no open session is deleted at once and its unit freed. A restart deletes every
open session's machine by its sandbox id, holding one unit per machine until the delete answers. A warm state is a slot
too: alone on the state's own machine (index 1, the whole budget), which its end deletes as before. A session's
``worker`` names its ``host`` and ``slot {index, memory_gib}``, and its ``meters`` add ``memory_gib``,
``memory_share`` (its reserve over the host's budget) and ``memory_peak_gib`` (measured, when the tier read it).

Worlds in sessions (slice 3, 18 Nov 2026). A scene session opened with ``world: {id}`` and no ``version`` is the
world's writing session for its tenant, scope and world; one opened with a pinned ``version`` is a reader, as many as
anyone likes, and never saves. A second writing session opened while one is open is refused ``WORLD_HELD`` (409),
naming the holder; the hold is read from the open session records themselves (``_world_writer``), so it ends however
the session ends (closed, idle, ``max_s``, lost, a restart) and nothing can hold a world after its session. After each
``exec`` of an attached writer that the worker answered (exit 0, even when the caller's Python raised: the scene may
have changed), the engine runs the session's ``save`` itself as an internal call (``<exec call id>-save``, ``internal:
world_save`` on its ledger row and in the record a caller fetches by that id: its own record and meters, never in a
listing or the session's ``calls``, no caller slots), then writes
the saved ``out/scene.blend`` into the world at the scene's own path as the next version, create-only, with the version
the session last knew as ``if_version`` (``world.Worlds.change``; the bytes go from the staging output to the world by
a read link the engine signs, never a caller's). The exec settles only after that, its result's ``world`` saying
``{id, version}``, the version that now holds the scene; a caller's own ``save`` on a writer commits the same way, from
its own output. The save is a change to one path, the scene's own, so a file operation on another path is merged and
the writer keeps saving: its commit lands on the new head. A commit that only lost its version to other changes (a
``WORLD_MOVED`` naming no paths) is made again from the same staged bytes, up to ``WORLD_SAVE_TRIES`` times, and the
scene is saved once. When a change took the scene file itself (``WORLD_MOVED`` naming it), those tries run out, or
the save or the storage fails, the head stays the truth and nothing is overwritten: the session's ``world.detached``
names the code, the result says ``{id, version: <last committed>, detached}``, later execs run and save nothing, and
the hold is released, so a new writing session can open on the new head.
A world delete is refused ``WORLD_HELD`` while ``world_users`` finds anyone on the world: any open session on it
(writer or reader) or an unsettled call that loaded one of its versions. Both that check and the writer's hold read
this process's records; if a second engine process ever serves one store, both move into the store together.

Turns (several agents on one world, 20 Nov 2026). A call sent to the world (``world_call``, ``POST
/render/worlds/{id}/calls``: ``{scope?, if_version?, ...a session call}``) runs on its writer, found as the hold is
(``_world_writer``); with none, or a detached one, it is refused ``WORLD_NOT_OPEN`` (409), and an accepted key is
answered with its call id first, whatever became of the writer (``world_session``). Calls sent to the world run one at
a time in the order the engine accepted them: one that arrives while another runs waits in the session's ``line``
(memory only, at most ``WORLD_LINE_MAX`` = 16 waiting, then ``SESSION_BUSY``), and the next takes its turn only after
the one before it settled, its save and commit included, so each exec's version holds exactly that exec's change. A
waiting call's wall has not started. At its turn a call runs nothing and settles failed ``WORLD_NOT_OPEN`` when the
writer detached or ended meanwhile, and ``WORLD_MOVED`` naming the scene when it sent ``if_version: N`` and the scene's
path was touched between N and the head. A cancelled waiting call leaves the line and settles cancelled; when the
session ends, the waiting calls settle failed ``SESSION_CLOSED``. The session-id route never queues: a call sent there
while the session is busy is ``SESSION_BUSY`` as before. ``if_version`` is part of the request hash only when sent.
``world_presence`` reads who is on a world from the open session records (the writer, its running call and line with
each call's ``actor``, the pinned readers), and ``world_open`` says whether any session is open on it, which is when
the change feed (``world.Worlds.events``, ``service.Engine.world_events``) may hold a wait; a writer opening, ending or
detaching wakes the feed's waiters.

Determinism. A call's terminal record is a function of its ledger rows, ``result.json`` and the tier's meters (its
finish time is the worker's), so two replicas settling one call during a rolling restart write the same row and delete
the same worker.

Several gateways (part 5 item 21, 8 Dec 2026). Several gateways may serve one address over one state folder and one
store. Each top-level call and session runs only while its gateway holds the unit's lease (``leases``, ``lease.Leases``):
claimed before a machine is minted, asked again every ``LEASE_RETRY_S`` while another gateway holds it, renewed every
third of its life; a gateway that loses it stops and settles nothing, and a settled unit gives its lease up and drops
it. Each gateway writes its own ledger directory (``peers.ledger_dir``) and reads the others' read only every
``PEER_REFRESH_S`` (``peers``): a read by id, a wait and a listing answer another gateway's calls and sessions as its
ledger last said (without ``waiting``, which is that gateway's line), only the holder acts on a unit (``_get``), and the
hygiene sweep first reads the others fresh and spares every machine their open work or kept workers name. A settled
unit marks its lease ended, so a copy of the same id accepted elsewhere takes its end instead of running; each key is
reserved in the store, so another request under a key another gateway accepted settles ``IDEMPOTENCY_CONFLICT``; a
cancel or close for a unit another gateway holds is left as an ask its holder acts on at its next renewal; and a
stopped gateway's open calls are adopted (``_adopt_lapsed``) and its sessions closed once their leases lapse. With
one gateway there is no other directory, and nothing changes.

Concurrency. The dispatcher lives on the gateway's asyncio loop: each call and each session is one asyncio task, and
every wait is an asyncio primitive. The tiers and staging do their blocking I/O off the loop. ``clock`` and
``poll_interval_s`` are the dispatcher's only notion of time, so the contract tests drive it with a fake clock.
"""
from __future__ import annotations

import asyncio
import hashlib
import inspect
import json
import math
import os
import re
import threading
import time
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field, replace as dc_replace
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping, Sequence

from .ops import (CPU_SEAT_UNITS, GPU_MACHINES, MACHINE_TYPES, OPS, PUBLIC_VIDEO, RUNS_CALLER_CODE, OpSpec, check_consent_bytes,
                  consent_requirement, cpu_seat_units, effective_cpu_seats, egress_hosts, gpu_bound, gpu_seat_vram_gib,
                  image_carries_of, reuses, shares, takes_whole)
from .weightsets import NotMirrored, uses_mirrored_weights
from .protocol import (KEEP_DIR, finished_file, KEEP_WARM_MAX_S, KEEP_WARM_S, LINE_MAX_S, OUTPUT_MAX_BYTES, PRIORITIES, TRAINING, SCENE_ACTIONS, SESSION_FAMILIES, BLENDER_SESSION_DEFAULT_MEMORY_GIB, CarriedCall, Input, RenderCall, RenderRefusal, RenderResult,
                       SHA256_RE, SessionOpen, SessionRecord, Tenant, WorkerCall, WorkerResult, WorkerSession, WorldLoad,
                       TERMINAL_STATES, UPLOAD_DEFAULT_SCOPE, canonical_sha256, egress_triple, inputs_sha256, is_error_code, iso, joined,
                       request_sha256, unix_of, upload_scope)
from .utilization import resolve_vcpus_from_handle
from .tiers.pool import ASKS, LARGE_CORES, is_berth
from .tiers.base import SHARED_DELETE_S, CreateRefused, Slot, TierHandle, TierState, batch_job_record
from .lease import LedgerFenced, SKEW_S
from . import light, run_record
from .world import scope_of, touched

#: A call's polls start at most this often. On ACA each poll is the worker's heartbeat, a 25 s long-poll exec that
#: returns within 0.2 s of the exit (``tiers/aca.py``), so the next one starts at once and an exit is seen as it lands
#: (it was up to about 20 s late with a 5 s exec and this pause); a poll that returns sooner (a Batch REST read, a
#: failed exec) waits out the rest of the interval.
POLL_INTERVAL_S = 15
#: The 16-core sandboxes run at once on Azure, and the default cap when an adapter supplies none: six (approved 17 Nov 2026; three
#: until 22 Dec 2026). On 20 Dec 2026 eight ran at once. A create Azure refuses puts its call back in line (``CreateRefused``).
MACHINES = 6
#: Maximum session slots per host by host memory class (standard < 128 GiB, large >= 128 GiB) and the memory
#: reserved for the host itself.
SLOTS_MAX = 8
SLOTS_MAX_LARGE = 10
HOST_LARGE_GIB = 128
HOST_RESERVE_GIB = 5
#: Idle duration (seconds) after which a ready session host with only idle sessions may be evicted under pool
#: capacity pressure (overridable via ``RENDER_SESSION_PRESSURE_IDLE_S``; 0 disables).
SESSION_PRESSURE_IDLE_S = 45
#: The most calls those machines run at once (each takes at most its op's ``seats``):
#: it sizes the gateway's pools.
CALLS_AT_ONCE = MACHINES * max(4, *(spec.seats for spec in OPS.values()))
#: A batch whose completed pieces average more than this many seconds is long for the express rule.
EXPRESS_PIECE_S = 120
#: Why a call in line took no unit at a serve of the line (``_line_hold``), the keys of a row's ``held``: Azure
#: refused its create and it waits out the pause; no unit of the pool is free (``_grant``'s ``RENDER_CAPACITY_FULL``,
#: or none left over); its tenant's ``max_running`` is reached; another refusal of ``_grant``; another workspace waits
#: and this one holds its fair share; the express rule keeps the last free machine for a short job; or it could take
#: one but stands behind a call ahead of it in line.
HOLD_REASONS = ("AZURE_BACKOFF", "POOL_FULL", "RENDER_TENANT_BUSY", "REFUSED", "FAIR_SHARE", "EXPRESS",
                "AHEAD_IN_LINE")
#: The rule is off from this many machines up: with six, fair share alone keeps a machine near for short work.
EXPRESS_BELOW = 6
#: Suggested wait before the caller retries a capacity refusal.
RETRY_AFTER_S = 10
#: A call in line reads its own deadline and the reserves (a reserve the host drops frees room with no unit freed) at
#: least this often, in real seconds, besides every time a unit frees.
LINE_CHECK_S = 5.0
GPU_RETRY_AFTER_S = 60
SESSION_BUSY_RETRY_S = 5
#: A drain before a gateway deploy (``Dispatcher.drain``, ``POST /admin/drain``): while it is set the engine admits no new
#: call or session and answers ``RENDER_CAPACITY_FULL`` with this Retry-After, the refusal every caller already parks on
#: (the Runtime's render connectors, the MCP's ``retry_after_s``, the example client); calls already open or in line run to
#: their end. It ends by itself after at most ``DRAIN_MAX_S``, so a deploy that never comes blocks nobody for long, and a
#: new revision (a new process) starts undrained.
DRAIN_RETRY_S = 30
DRAIN_MAX_S = 1800
#: The calls sent to a world that may wait for their turn behind the one its writer runs (module docstring, Turns).
WORLD_LINE_MAX = 16
#: A group's ``admission.per_minute`` counts the sessions admitted in the last ``ADMISSION_WINDOW_S`` seconds.
ADMISSION_WINDOW_S = 60
#: The weight of the newest measurement in the mean time a holder keeps its units (``_unit_s``), which
#: ``expected_wait_s`` reads.
UNIT_S_WEIGHT = 0.2
#: How often a call or session waiting for its lease (another gateway, or this gateway's last process under another
#: name, holds it) asks again (module docstring, Several gateways).
LEASE_RETRY_S = 5.0
REFUSAL_WINDOW_S = 300
#: The worker kills its op at the wall and still uploads the log and ``result.json``; the dispatcher cancels a worker
#: that has shown no exit this long after the wall.
WALL_GRACE_S = 120
#: A poll or a session's state read that has not answered in this long is left behind and asked again. An honest one
#: answers within 330 s (a mailbox exec's own limit, ``tiers/gce.py``), and a machine no command reaches for 600 s turns
#: itself off (``WORKER_SUSPEND_S + SHARED_DELETE_S``), so this stands between the two.
POLL_ANSWER_S = 420
#: How long a start may take to answer (``_submit_answered``): on a machine that is already up ``POLL_ANSWER_S``, on one it
#: makes this or the tier's ``lead_s``, whichever is longer. A cancelled call waits only ``START_CANCEL_S`` more for it,
#: so a machine about to come up is taken down by the usual path. 22 Dec 2026: a start whose first command was never sent
#: held its call ``running`` with no machine; the wall and the cancel are read only once a call has its handle.
START_ANSWER_S = 900
START_CANCEL_S = 30
#: A cancelled call that is still open after this long is ended from outside its own run (``_end_cancelled``): past the
#: ``POLL_ANSWER_S`` an honest answer may take. 24 Dec 2026: a call was cancelled five minutes in, its machine was deleted, and
#: it stayed ``running`` for 39 hours, until a restart; no engine update can begin while a call is open.
CANCEL_ENDS_S = 600
#: What a settling call gives its tier to let the machine go and to read its meters, each: then it settles without them.
SETTLE_ANSWER_S = 180
#: The least time a poll gets when the call's wall is near or past.
POLL_LEAST_S = 30
#: ``UNKNOWN_OUTCOME``: started, no readable result by ``wall_s + 300``.
RESULT_GRACE_S = 300
#: Links and slots outlive the tier's lead and the op's wall by this margin.
LINK_MARGIN_S = 300
WAIT_MAX_S = 180
MAX_ATTEMPTS = 2
#: How many callers' scripts the engine remembers at once (``Dispatcher._scripts``).
SCRIPTS_MAX = 20_000
#: Reads of an exited side attempt's result, a poll apart, before it counts as one that left none.
SIDE_RESULT_READS = 3
#: Side-pool refusal codes indicating transient/infra failures worth resting the pool; caller errors never rest it.
SIDE_REST_CODES = frozenset({"WORKER_CREATE_FAILED", "UNKNOWN_OUTCOME", "EGRESS_POLICY_UNVERIFIED"})
#: A call whose machine the provider took back (``reclaimed``: a Google Spot machine preempted) is taken over on a new
#: machine up to this many attempts in all (module docstring, Attempts); a lost one keeps ``MAX_ATTEMPTS``.
RECLAIM_ATTEMPTS = 3
#: After this many reclaims of one call its next attempt runs on demand only, which Google never takes back.
RECLAIMS_TO_ON_DEMAND = 2
WARM_IDLE_MAX = 4
#: An idle warm worker is offered to a new call only this long after its last call: the sandbox suspends after 300 s
#: idle and deletes itself 1800 s after that (``tiers/aca.py``), and a stored sandbox id that is gone is refused by
#: the tier, never replaced, so a worker near the end of its life is left to go.
WARM_TTL_S = 1500
#: A warm state (module docstring, Warm states) is offered to a new call this long after its last call settled, then
#: deleted, unless a call set its own ``limits.keep_warm_s`` (0 to ``protocol.KEEP_WARM_MAX_S``): the default keep,
#: 15 s (60 s until 21 Dec 2026, 360 s until 1 Dec 2026), so a default state is deleted before it is ever read while idle.
STATE_TTL_S = KEEP_WARM_S
#: An idle state kept longer than this is read (one ``session_state`` exec, which also resets the sandbox's 300 s
#: suspend clock) this often while it waits, so a kept state is never resumed from a suspend, and one that stopped
#: answering ``ready`` is deleted then rather than handed to a call.
STATE_HEARTBEAT_S = 240
#: The state's session server exits this long after its last call, a backstop past the longest keep for an engine
#: that restarted or scaled to zero (the sandbox then suspends 300 s after its last exec and deletes itself 300 s
#: later, whatever the server does).
STATE_SERVER_IDLE_S = KEEP_WARM_MAX_S + 60
#: A state's hard life: a call is offered one only while the call's whole wall still fits before it.
STATE_MAX_S = 2 * 3600
#: Idle states one tenant may keep under one scope.
STATE_IDLE_MAX = 2
#: How often a state that is loading is read.
STATE_LOAD_POLL_S = 1.0
#: How long a machine its call has left is kept for the same tenant and scope's next shared call (``_release_machine``).
#: 15 s from 17 Nov (45 since 11-14, 120 before): the next call of a busy scope comes within the Runtime's 10 s line
#: poll (``LINE_FRONT_POLL_SECONDS``) or a refused call's 10 s retry (``RETRY_AFTER_S``), and an agent's next call
#: seconds after its last one settled. A machine held 45 s for no one was the largest loss: eight cold encodes used
#: 42.4% of the core time paid with every machine held 45 s (5 runs, 14 Nov) and 80.2% when the machines were deleted
#: as they freed (1 run, 17 Nov) (measured in our own render experiments, Nov 2026). From 17 to 21 Nov a machine was
#: held only while its scope ran another call, and every sequential call paid a create and the 3 s egress probe (21 Nov,
#: 10 of 10 calls 2 s apart on new machines), so the hold was kept short instead. 8 s since 19 Dec (391 held sandboxes taken
#: again 58 times, 43 within 8 s). 5 s since 27 Dec 2026: over 48 h of live ``ACA 3XL`` sandboxes (1,920 machines, 815 reuses)
#: reusing saved ~3.0 s of egress probe while 8 s idled 17,572 s (~$179/mo), so 5 s keeps ~82% of reuses (nearly all
#: Blender/physics <= 5 s) while cutting idle linger by ~34% (~$58/mo net; pooled big VMs use ``pool.Rules.hold_s`` instead).
#: An idle machine holds no unit and is the first thing deleted when a create needs its room (``_trim_warm``).
MACHINE_IDLE_S = 5
#: Wave-aware asymmetric idle hold for cold-boot machines (GCE): keep an unproven first-shot VM briefly
#: (``GCE_IDLE_FIRST_S``), scale one proven multi-call wave survivor's hold proportionally to its measured active op
#: time between ``GCE_IDLE_TAIL_MIN_S`` and ``GCE_IDLE_TAIL_S`` (``GCE_IDLE_WORK_RATIO``), and drain excess idle burst
#: VMs quickly (``GCE_IDLE_EXCESS_S``), always returning to 0 VMs at rest (strict scale-to-zero).
GCE_IDLE_FIRST_S: dict[str, float] = {"cpu": 12.0, "g4": 10.0, "l4": 15.0}
GCE_IDLE_TAIL_MIN_S: dict[str, float] = {"cpu": 12.0, "g4": 12.0, "l4": 15.0}
GCE_IDLE_TAIL_S: dict[str, float] = {"cpu": 35.0, "g4": 25.0, "l4": 35.0}
GCE_IDLE_WORK_RATIO: dict[str, float] = {"cpu": 0.75, "g4": 0.5, "l4": 0.75}
GCE_IDLE_EXCESS_S: float = 5.0
#: Maximum concurrent MPS GPU slots per confirmed GPU VM (further bounded by VRAM minus ``GPU_RESERVE_GIB``).
GPU_PACK_MAX: dict[str, int] = {"l4": 2, "g4": 3}
GPU_RESERVE_GIB: float = 2.0
#: Per-scope wave concurrency caps for cold-boot batches (overridable via ``RENDER_WAVE_CAP_{CPU,L4,G4}``; 0 disables).
WAVE_CAP: dict[str, int] = {"cpu": 4, "l4": 4, "g4": 3}
#: Fast warm-queue handoff wait (seconds) before cold-booting a new VM when a compatible same-scope VM is running
#: on a cold-boot tier (overridable via ``RENDER_HANDOFF_WAIT_S`` or ``RENDER_HANDOFF_WAIT_{CPU,G4,L4}_S``; 0 disables).
HANDOFF_WAIT_S: dict[str, float] = {"cpu": 20.0, "g4": 35.0, "l4": 60.0}
#: Boot-aware handoff wait (seconds) while a compatible same-scope VM is still booting (``sandbox_id is None``), so
#: concurrent plain calls pack onto slots 2..N the instant boot finishes instead of timing out mid-boot and spawning
#: duplicate cold VMs (overridable via ``RENDER_HANDOFF_BOOT_WAIT_{CPU,G4,L4}_S`` or ``RENDER_HANDOFF_BOOT_WAIT_S``).
HANDOFF_BOOT_WAIT_S: dict[str, float] = {"cpu": 45.0, "g4": 80.0, "l4": 130.0}
#: Brief grace wait (seconds) when a compatible active warm VM (``sandbox_id is not None``) is saturated (0 free seats)
#: and the overflow backlog is small, avoiding a 40-120 s cold boot for a short render (strictly < 35% of cold-boot
#: time; overridable via ``RENDER_SATURATED_SEAT_WAIT_{CPU,G4,L4}_S`` or ``RENDER_SATURATED_SEAT_WAIT_S``; 0 disables).
SATURATED_SEAT_WAIT_S: dict[str, float] = {"cpu": 10.0, "g4": 15.0, "l4": 20.0}
#: The tier's warm spares are asked for at most this often (``_ask_spares``).
SPARES_EVERY_S = 10.0
#: Idle machines one tenant can keep under one scope.
MACHINE_IDLE_MAX = 3
#: A machine that frees this soon after Azure refused a create is deleted rather than kept idle: the refusal means an
#: idle box of ours stands in the way of someone's work.
REFUSED_RECENT_S = 10
#: A shared call stops asking for machines after this many creates failed outright (a refusal Azure kept up past
#: ``sandbox.CREATE_PATIENCE_S``, a missing image, an egress that would not verify; never Azure having no room,
#: ``AZURE_FULL_RETRY_S``); items with no machine then fail with the last create's error.
MACHINE_CREATE_TRIES = 2
#: Backoff after a tier refuses a create for capacity or rate. These refusals count no attempt.
AZURE_FULL_RETRY_S = (15, 30, 60)
#: For this long after such a refusal the engine counts one machine fewer (``_pool_free``), so the next freed unit does
#: not ask Azure at once for the machine it just refused.
AZURE_FULL_FRESH_S = 60
#: A session host's create that Azure refuses for room or rate (after its unit was granted) is asked again only this
#: many times, after the first waits of ``AZURE_FULL_RETRY_S`` (15 s, then 30 s), before its sessions end
#: ``RENDER_CAPACITY_FULL``.
SESSION_FULL_TRIES = 2
#: The programs whose last measured work is remembered (``_note_work``).
WORK_SEEN_MAX = 2000
#: A program is edited between runs, and each edit was a program the engine had never seen: 29 long renders of a sample of 305
#: (21 to 25 Dec 2026) ran on sandboxes, a quarter of its cost, and a sandbox does the same work for about 2.5 times the
#: money of a big VM. So a program with no measure of its own goes by its series: the caller's (tenant and scope) last
#: runs of a file of that name, how each came out against the row's own estimate. The middle one of the last
#: ``SERIES_KEPT`` speaks, once there are ``SERIES_LEAST``.
SERIES_KEPT, SERIES_LEAST = 5, 2
#: A program with neither a measure nor a series is guessed at this share of the time its caller allows it, and never under the
#: row's figure. Of 4,413 sandbox.run machines (21 to 26 Dec 2026) those allowed 600 s worked 16 s at the median, 900 s
#: included 73 calls >= 150 s ($32.36/4.55d on sandboxes), 1,800 s 155, 2,400 s 575 and 3,600 s 1,075. At 0.17, wall >= 900 s
#: clears HEAVY_S (150 s) while wall 600 s stays at 102 s on sandboxes (only 3.3% ran >= 150 s).
LIMIT_WORK_SHARE = 0.17
#: What a job needs of a shared big VM (``_need``) is said by the last ``NEED_KEPT`` runs of its program, else of its series, else, for an
#: op of our own code, of the op, once ``NEED_OP_LEAST`` have run. Its memory gets a quarter and ``NEED_SPARE_GIB`` on top. One that took over
#: ``NEED_NEAR_WALL`` of its time limit alone **and** used at least ``NEED_NEAR_WALL_CORES`` (half a machine), or over ``NEED_CLOSE_WALL``
#: of its limit using at least half that, is said to need every core, which is the most weight against its neighbours; low-CPU I/O or
#: single-thread runs near their wall keep their measured core count instead of locking 30 idle cores alone (27 Dec 2026).
NEED_KEPT, NEED_OP_LEAST, NEED_SPARE_GIB, NEED_NEAR_WALL = 3, 3, 1.0, 0.5
NEED_NEAR_WALL_CORES, NEED_CLOSE_WALL = 16.0, 0.85
#: A machine several small calls share, as one job beside others: cores, GiB.
SEATS_NEED = (8.0, 24.0)
#: Default memory reservation (GiB) for unseen whole-machine jobs before any run is measured; ``sandbox.run`` and unprofiled
#: ops inherit ``Rules.gib`` (e.g. 34 GiB under Stage 1) so unseen ``sandbox.run`` stays OOM-free while lighter ops pack.
OP_DEFAULT_GIB: dict[str, float] = {
    "blender.render": 6.0,
    "physics.run": 6.0,
    "fluid.sph": 4.0,
    "video.frames": 4.0,
    "media.evidence": 4.0,
    "audio.process": 4.0,
    "robot.move": 4.0,
    "env.rollout": 4.0,
    "structure.collapse": 4.0,
}
#: A job that ran out of memory beside others is run again alone, once, when it ended inside this part of its time limit: its
#: caller stops waiting one limit after the start.
RERUN_ALONE = 0.5
#: The memory a job surely has on a big VM of its own: a job that ran out below it beside others would not have alone.
ALONE_GIB = 110.0
#: What one core of a big VM does in a second, in seconds of a sandbox's core (19 Dec 2026, the glass scene: 144.5 s on 16
#: cores, 50.5 s on 32). A run measured there is counted as what a sandbox would have worked, or a program that fits a VM
#: well would read as light and go back to a sandbox.
CORE_SPEED = {
    "f16ads_v7": 1.43,
    "f32ads_v7": 1.43,
    "f64ads_v7": 1.43,
    "f16als_v7": 1.43,
    "f32als_v7": 1.43,
    "f16alds_v7": 1.43,
    "f32alds_v7": 1.43,
}
#: A previs scene larger than this is not read before its machine is chosen (``previs_work_s``).
SCENE_READ_MAX = 1024 * 1024
#: The window ``load()`` reports utilization over (module docstring, Meters).
UTILIZATION_WINDOW_S = 3600
#: A worker made ahead of a call (``prepare_worker``) that no call took this long after it was asked for is deleted:
#: its caller's submit was refused or never came, and nothing is left idle for it.
PREPARED_TTL_S = 120
#: A staging output link is signed again on a view when it has less than this left.
RESIGN_BEFORE_S = 3600
OUTPUT_LINK_S = 24 * 3600
#: A session that has not loaded in this long after its worker may start (the tier's ``lead_s`` is added: a GPU node
#: takes minutes to allocate and boot before the scene starts to load) fails ``SESSION_LOAD_FAILED``.
SESSION_LOAD_S = 900
#: How long a ``work`` session's home snapshot is offered after it was taken (``_snapshot_offer``): within the day
#: every staging file lives, so an offered link never names a file the staging rule already removed. A cache: tenant,
#: scope, world and image scoped, expiring, never authority (``worker/session_snapshot.py``).
SNAPSHOT_TTL_S = 20 * 3600
#: ``resume`` deletes a render worker no open call names only once it is this old, so a worker another replica made
#: after this one read the ledger is never taken from under its call.
RESUME_SWEEP_GRACE_S = 60
#: After a restart a running call with no handle starts again; that start ends inside the tier's ``lead_s`` (a GPU
#: node's ``allocate_s + boot_s``), and never before this, or the call settles ``WORKER_LOST`` (10 Dec 2026: a start
#: that found its machine deleted waited 12 hours as ``WORKER_STARTING`` and held every deploy's drain).
RESUME_START_MIN_S = 600
#: A pre-restart running call with no recorded worker/handle and no live cloud VM older than this is proven dead and
#: auto-settled ``WORKER_LOST`` in ``_settle_gone`` (matches ``gateway_busy.DEAD_AFTER_S``: no VM boot takes an hour).
DEAD_AFTER_S = 3600
#: A split capture's part output, the file its join reads as ``parts/<index>.mp4``.
JOIN_PART = "out/capture.mp4"
#: The file a scene session's ``save`` writes (``worker/session_blender.py``), which a world's writing session commits
#: at its scene's own path (module docstring, Worlds in sessions); and how long the engine's read link to it, which
#: the world store copies from, lasts.
SAVED_SCENE = "out/scene.blend"
WORLD_COPY_LINK_S = 3600
#: How many times a writing session's commit is made when it only lost its version to changes on other paths (each
#: is ``world.CHANGE_TRIES`` create-only tries); the saved bytes stay in staging, so the scene is saved once.
WORLD_SAVE_TRIES = 3
#: The measured quantities a call with items sums over its items (``Meters``' numeric fields).
ITEM_METERS = ("wall_s", "running_s", "vcpu_s", "gib_s", "gpu_s", "node_s", "transfer_in_bytes", "transfer_out_bytes",
               "cpu_s")
#: The engine's ledger kinds and the field that names each row's record.
ENGINE_KINDS = {"render_call": "call_id", "worker": "name", "batch_job": "job_id", "render_session": "session_id"}
#: How long an ended call, session, worker or job is kept, in memory and in the ledger (module docstring, Retention).
RETAIN_S = 2 * 24 * 3600
#: How often an engine with other gateways reads their ledgers again (``Dispatcher.peers``).
PEER_REFRESH_S = 10.0
#: How often a running engine forgets what passed ``RETAIN_S``.
EVICT_EVERY_S = 3600
#: A finished call is thinned (``finished_row``) in memory this long after it ended, by the hourly pass: its settle,
#: its join and its parent's view have long read what is dropped.
THIN_AFTER_S = 600
#: What a finished render call keeps of its grants: the blobs its outputs were written to, read by its id or key until it
#: is forgotten, and the world files a session's exec brought in. Upload slots, staged inputs, the result blob, a batch's
#: item bookkeeping and the lead are a running call's alone.
FINISHED_GRANTS = ("output_blobs", "held")
#: What a finished call keeps of the image report its worker copied into the result: which image ran it. The report itself
#: (binaries, weights, versions: about 39 KB) is the same for every call on that image and stays in the image
#: (/opt/render/IMAGE.json) and in MANIFEST.json; nothing reads it from a call. On 2 Dec 2026 a 212 MB ledger was 95%
#: finished calls' running-only fields and this copy, and the gateway that folded it at its start ran out of memory.
IMAGE_IDENTITY = ("name", "recipe_sha256", "inputs_sha256", "built_at")
#: The kinds a compaction folds and may drop (``Dispatcher._retained``); every other row is copied as it was.
COMPACTED_KINDS = frozenset({"render_call", "render_session", "worker", "batch_job"})


def finished_grants(grants: Any) -> Any:
    """A finished call's grants: ``FINISHED_GRANTS`` only. A call that held grants still holds a truthy one, which is
    how a view tells an item that ran from a batch's parent (``Dispatcher.record``). Grants already thin come back as
    they are, so a record thinned before is not counted as changed and no compaction rewrites the ledger for it."""
    if not isinstance(grants, Mapping) or not grants:
        return grants
    kept = {k: grants[k] for k in FINISHED_GRANTS if k in grants}
    if len(kept) == len(grants) or (not kept and dict(grants) == {"finished": True}):
        return grants
    return kept or {"finished": True}


def finished_worker(worker: Any) -> Any:
    """A result's worker block with its image report cut to ``IMAGE_IDENTITY``; every other fact kept."""
    image = worker.get("image") if isinstance(worker, Mapping) else None
    if not isinstance(image, Mapping) or set(image) <= set(IMAGE_IDENTITY):
        return worker
    return {**worker, "image": {k: image[k] for k in IMAGE_IDENTITY if k in image}}


def finished_row(kind: str, doc: Mapping[str, Any]) -> Mapping[str, Any]:
    """A folded ledger record without what only a running call needs, once its result is terminal: the worker call
    (sent only to a call that still runs), the grants but ``FINISHED_GRANTS``, and the copied image report but the
    image's identity. Its request, state, outputs, items, meters, error, handle and idempotency key are kept, so a
    repeat by key, a read of its outputs, its receipt and its money read as before for the whole ``RETAIN_S``. Every
    other kind, and a call still open, is returned as it is."""
    result = doc.get("result") if kind == "render_call" else None
    if not isinstance(result, Mapping) or result.get("state") not in TERMINAL_STATES:
        return doc
    worker = finished_worker(result.get("worker"))
    grants = finished_grants(doc.get("grants"))
    if "worker_call" not in doc and worker is result.get("worker") and grants is doc.get("grants"):
        return doc
    thin = {k: v for k, v in doc.items() if k != "worker_call"}
    if "grants" in doc:
        thin["grants"] = grants
    thin["result"] = {**result, "worker": worker} if "worker" in result else dict(result)
    return thin


class CapacityRefusal(RenderRefusal):
    """A call or session the engine cannot accept now (HTTP 503): ``RENDER_CAPACITY_FULL`` (a GPU call or session
    with no free node, ``can_start``) or ``RENDER_TENANT_BUSY``, with the seconds to wait before submitting again under
    the same key and the count that refused it."""

    def __init__(self, code: str, message: str, *, retry_after_s: int, running: int, capacity: int) -> None:
        super().__init__(code, message, 503)
        self.retry_after_s, self.running, self.capacity = retry_after_s, running, capacity

    def answer(self) -> dict[str, Any]:
        return {"error": self.doc(), "retry_after_s": self.retry_after_s, "running": self.running,
                "capacity": self.capacity}


class NoUnitFree(RenderRefusal):
    """An accepted call lost the machine it rode, held no unit of its own and found none free (``_take_unit``): never
    its end, it stands in line again."""


class BusyRefusal(RenderRefusal):
    """A session that cannot take a call now (HTTP 409), with the seconds to wait."""

    def __init__(self, code: str, message: str, *, retry_after_s: int) -> None:
        super().__init__(code, message, 409)
        self.retry_after_s = retry_after_s

    def answer(self) -> dict[str, Any]:
        return {"error": self.doc(), "retry_after_s": self.retry_after_s}


# -- the ledger --------------------------------------------------------------------------------------------

#: A segment's name: its generation and its place in it (``LedgerFiles``).
SEGMENT_RE = re.compile(r"^g(\d{6})-(\d{6})\.jsonl$")
DONE_RE = re.compile(r"^g(\d{6})\.done$")


class LedgerFiles:
    """Where the ledger's rows live, for both of its writers (the gateway's own kinds and the engine's ``Ledger``) and
    every reader, behind one lock. Two layouts:

    - one file, ``<directory>/receipts.jsonl`` (``segment_bytes`` None): the Azure Files share's layout, unchanged.
    - segments, ``<directory>/ledger/g<generation>-<n>.jsonl`` (``segment_bytes`` set): for a bucket mounted as files,
      where every fsync uploads the whole file, so a file is kept small. A segment ends at ``segment_bytes`` and at every
      start (a start never appends to a segment a crash may have torn). A rewrite (``Ledger.compact``) writes the next
      generation, and that generation counts only once its ``g<generation>.done`` is on disk; then the older ones and
      the old single file go. Generation 0 needs no mark. A generation above the counted one with no mark is a rewrite
      a crash stopped, ignored and removed at the next start.

    Rows are read in order: the old single file first while the counted generation is 0 (a ledger carried over from the
    one-file layout, so the way back and forth reads the same rows), then the counted generation's segments by number.
    A torn row (a crash mid-write) is skipped by every reader; in the one-file layout its line is ended once read.

    Group commit (``commit_s``). With ``commit_s`` None every ``append`` writes and fsyncs its rows before it returns.
    With ``commit_s`` set (the gateway, 0.05 s), an ``append`` only queues its rows in memory, in order, and returns at
    once; one committer thread writes everything queued as one write and one fsync per file, at most once every
    ``commit_s`` (the first rows after a quiet spell at once). The promise that a row is on disk before the act it
    records moves from the append to the act: an act waits for the rows written before it (``durable``, ``wait``,
    ``settled``; ``AfterLedger`` makes a thread pool's every task wait so), and ``flush`` commits now, in the caller's
    thread. Every reader (``lines``, ``tidy``, a rewrite's ``commit``) flushes first, so it reads every row appended
    before it. A failed write keeps the rows queued (the next commit writes them again, never a row twice: a file
    already written is not written again) and fails every act waiting on them, as a failed append failed its caller.

    Fencing (``fence``, ``lease.Fence.check``): one process writes a ledger. With a fence set, every write, a rewrite's
    commit, a start's tidy and every ``AfterLedger`` act check it first, and a process another process of the same
    gateway has taken the ledger from is refused ``LEDGER_FENCED`` (``lease.LedgerFenced``): its rows stay unwritten
    and every act waiting on them fails by that name."""

    def __init__(self, directory: str | Path, segment_bytes: int | None = None, *,
                 commit_s: float | None = None, reader: bool = False) -> None:
        self.directory = Path(directory)
        #: A reader of another gateway's ledger (``peers.Peers``): it never writes, flushes, ends a torn line or
        #: rewrites; a torn row there is a row its gateway is writing just then, skipped and read at the next pass.
        self.reader = reader
        self.path = self.directory / "receipts.jsonl"
        self.segment_bytes = int(segment_bytes) if segment_bytes else None
        self.segments_dir = self.directory / "ledger"
        #: The files' lock: one writer of the files at a time (a commit, a reader ending a torn line, a rewrite).
        self.lock = threading.Lock()
        #: The segment new rows go to and the bytes in it (segments only); a start opens a new one on its first append.
        self._current: Path | None = None
        self._generation: int | None = None
        self._size = 0
        #: Group commit (class docstring): the queue's lock, the rows queued and not yet written, how many appends
        #: were made and how many of them are on disk, and the acts waiting for a count to be on disk.
        self.commit_s = float(commit_s) if commit_s else None
        self._queue = threading.Condition(threading.Lock())
        self._pending: list[bytes] = []
        self._written = 0
        self._durable = 0
        self._waiters: list[tuple[int, Any]] = []
        self._committer: threading.Thread | None = None
        self._last_commit = 0.0
        #: Files written whose fsync failed (fsynced again before the next rows count), and whether the last write
        #: failed midway (the one-file layout ends its line first).
        self._unsynced: set[Path] = set()
        self._torn = False
        #: The ledger's fence (class docstring, Fencing): raises ``lease.LedgerFenced`` once this process may write no
        #: more; None checks nothing (one process, the tests, a reader).
        self.fence: Callable[[], None] | None = None

    def check_fence(self) -> None:
        """Raise ``lease.LedgerFenced`` when another process of this gateway has taken the ledger."""
        if self.fence is not None:
            self.fence()

    # -- the layout's names -----------------------------------------------------------------------------------------

    def _segments(self) -> list[tuple[int, int, Path]]:
        if not self.segments_dir.is_dir():
            return []
        found = []
        for entry in self.segments_dir.iterdir():
            match = SEGMENT_RE.match(entry.name)
            if match:
                found.append((int(match.group(1)), int(match.group(2)), entry))
        return sorted(found)

    def _done(self) -> set[int]:
        if not self.segments_dir.is_dir():
            return set()
        return {int(m.group(1)) for e in self.segments_dir.iterdir() if (m := DONE_RE.match(e.name))}

    def generation(self) -> int:
        """The generation that counts: the highest one marked done, else 0."""
        return max(self._done() | {0})

    def _segment(self, generation: int, n: int) -> Path:
        return self.segments_dir / f"g{generation:06d}-{n:06d}.jsonl"

    def files(self) -> list[Path]:
        """The files that hold the ledger now, in reading order."""
        if self.segment_bytes is None:
            return [self.path] if self.path.exists() else []
        live = self.generation()
        old = [self.path] if live == 0 and self.path.exists() else []
        return old + [path for gen, _n, path in self._segments() if gen == live]

    # -- reading ----------------------------------------------------------------------------------------------------

    def lines(self, read_to: dict[Path, int] | None = None) -> Iterator[bytes]:
        """Every line in order, one at a time (a torn last line of a file included: its reader skips it). ``read_to``
        receives each file's bytes read, the mark ``Rewrite.commit`` copies on from. The rows queued are written
        first (a ``reader`` holds none)."""
        if not self.reader:
            self.flush()
        for path in self.files():
            read = 0
            torn = False
            try:
                handle = open(path, "rb")
            except FileNotFoundError:
                continue
            with handle:
                for line in handle:
                    read += len(line)
                    torn = not line.endswith(b"\n")
                    yield line
            if read_to is not None:
                read_to[path] = read
            if torn and self.segment_bytes is None and not self.reader and self._may_write():
                with self.lock, open(path, "ab") as f:   # ended, so the next row is a row of its own
                    f.write(b"\n")
                if read_to is not None:
                    read_to[path] = read + 1

    def _may_write(self) -> bool:
        try:
            self.check_fence()
        except Exception:  # noqa: BLE001 - fenced: the newest process ends the line itself
            return False
        return True

    def tidy(self) -> None:
        """A start's clean-up (segments only): the generations a finished rewrite left behind and a rewrite a crash
        stopped are removed, and the next append opens a new segment."""
        self._writer()
        self.check_fence()
        if self.segment_bytes is None:
            return
        with self.lock:
            self._commit_locked()
            live = self.generation()
            for gen, _n, path in self._segments():
                if gen != live:
                    path.unlink(missing_ok=True)
            for gen in self._done():
                if gen < live:
                    (self.segments_dir / f"g{gen:06d}.done").unlink(missing_ok=True)
            if live > 0:
                self.path.unlink(missing_ok=True)
            self._current, self._generation = None, None

    # -- writing ----------------------------------------------------------------------------------------------------

    def append(self, data: bytes) -> int:
        """Whole rows: on disk (fsynced) before the call returns, or with ``commit_s`` queued for the next group commit
        (class docstring). Returns the append's number, which ``durable`` and ``wait`` take."""
        self._writer()
        if self.commit_s is None:
            with self.lock:
                try:
                    self._write_locked([data])
                except _Unwritten as unwritten:
                    raise unwritten.error from None
                with self._queue:
                    self._written += 1
                    self._durable = self._written
                    return self._written
        with self._queue:
            self._pending.append(data)
            self._written += 1
            if self._committer is None or not self._committer.is_alive():
                self._committer = threading.Thread(target=self._commit_loop, name="ledger-commit", daemon=True)
                self._committer.start()
            self._queue.notify_all()
            return self._written

    def _write_locked(self, batch: Sequence[bytes]) -> None:
        """The rows written in order, one write and one fsync per file they go to, under ``lock``; first, a file whose
        last fsync failed is fsynced again. A failure raises ``_Unwritten``: how many rows are on disk and how many
        were written at all (a failed fsync leaves its rows written, never to be written again; a failed write leaves
        its rows and every later one to be written again, after a line end in the one-file layout and in a new
        segment)."""
        try:
            self.check_fence()   # class docstring, Fencing: before a byte is written
        except BaseException as error:
            raise _Unwritten(0, 0, error) from error
        self.directory.mkdir(parents=True, exist_ok=True)
        for path in sorted(self._unsynced):
            try:
                with open(path, "ab") as f:
                    os.fsync(f.fileno())
            except BaseException as error:
                raise _Unwritten(None, 0, error) from error
            self._unsynced.discard(path)
        groups: list[tuple[Path, int, bytearray]] = []   # (file, the first row's index, its rows' bytes)
        for n, data in enumerate(batch):
            target = self.path if self.segment_bytes is None else self._target(len(data))
            if groups and groups[-1][0] == target:
                groups[-1][2].extend(data)
            else:
                groups.append((target, n, bytearray(data)))
        for k, (target, first, data) in enumerate(groups):
            after = groups[k + 1][1] if k + 1 < len(groups) else len(batch)
            with open(target, "ab") as f:
                try:
                    if self._torn and self.segment_bytes is None:
                        f.write(b"\n")   # a write that failed midway may have left a row unended
                    f.write(data)
                    f.flush()
                except BaseException as error:
                    self._torn = True
                    if self.segment_bytes is not None:
                        self._current, self._generation = None, None   # never append after a row it may have torn
                    raise _Unwritten(first, first, error) from error
                self._torn = False
                try:
                    os.fsync(f.fileno())
                except BaseException as error:
                    self._unsynced.add(target)
                    raise _Unwritten(first, after, error) from error

    def _commit_locked(self) -> None:
        """Every queued row written (under ``lock``), then the acts waiting on them released; a failed write keeps the
        unwritten rows queued, fails the acts waiting on rows not on disk and raises."""
        with self._queue:
            batch, upto = self._pending, self._written
            self._pending = []
        if not batch and not self._unsynced:
            return
        base = upto - len(batch)   # every append up to ``base`` is written; those after ``_durable`` await an fsync
        try:
            self._write_locked(batch)
        except _Unwritten as unwritten:
            with self._queue:
                self._pending = list(batch[unwritten.written:]) + self._pending
                if unwritten.durable is not None:   # None: a file from an earlier write is still not fsynced
                    self._durable = max(self._durable, base + unwritten.durable)
                failed = [w for w in self._waiters if self._durable < w[0] <= upto]
                done = [w for w in self._waiters if w[0] <= self._durable]
                self._waiters = [w for w in self._waiters if w not in failed and w not in done]
            for _seq, future in done:
                future.set_result(None)
            for _seq, future in failed:
                future.set_exception(unwritten.error)
            raise unwritten.error from None
        with self._queue:
            self._durable = max(self._durable, upto)
            done = [w for w in self._waiters if w[0] <= self._durable]
            self._waiters = [w for w in self._waiters if w[0] > self._durable]
        for _seq, future in done:
            future.set_result(None)

    def flush(self) -> None:
        """Every row appended so far on disk now, in the caller's thread (the write's error raised)."""
        with self.lock:
            self._commit_locked()

    def _commit_loop(self) -> None:
        """The committer: waits for rows, then commits them, no sooner than ``commit_s`` after its last commit (a
        failed one is tried again a second later at the earliest)."""
        pause = self.commit_s or 0.0
        while True:
            with self._queue:
                while not self._pending:
                    self._queue.wait()
            wait = self._last_commit + pause - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last_commit = time.monotonic()
            try:
                self.flush()
                pause = self.commit_s or 0.0
            except BaseException:   # noqa: BLE001 - the waiting acts carry the error; the rows stay queued
                pause = max(1.0, self.commit_s or 0.0)

    def durable(self, seq: int | None = None) -> Any:
        """A ``concurrent.futures.Future`` done once append ``seq`` (every append so far, by default) is on disk,
        failed with the write's error when it could not be written."""
        future: Future = Future()
        # Nobody can cancel it: a request whose client had gone cancelled its own waiter here (``settled``), the commit
        # stopped at that one, and the acts behind it in the same commit were never released (21 Dec 2026: the polls of
        # four running calls never came back, and one call read ``running`` 36 minutes after its machine was gone).
        future.set_running_or_notify_cancel()
        with self._queue:
            seq = self._written if seq is None else seq
            if seq <= self._durable:
                future.set_result(None)
                return future
            self._waiters.append((seq, future))
            self._queue.notify_all()
        return future

    def wait(self, seq: int | None = None, timeout: float | None = None) -> None:
        """Block until append ``seq`` (every append so far, by default) is on disk; raises the write's error."""
        self.durable(seq).result(timeout)

    async def settled(self) -> None:
        """``wait`` for an async act: the loop goes on meanwhile."""
        await asyncio.wrap_future(self.durable())

    def _target(self, size: int) -> Path:
        """The segment the next ``size`` bytes go to: the current one while it has room, else a new one (always a new
        one for this process's first append and after a rewrite). Its size is kept here, so an append lists nothing."""
        if self._current is not None and (self._size == 0 or self._size + size <= self.segment_bytes):
            self._size += size
            return self._current
        live = self.generation()
        self.segments_dir.mkdir(parents=True, exist_ok=True)
        numbers = [n for gen, n, _p in self._segments() if gen == live]
        self._current = self._segment(live, (max(numbers) + 1) if numbers else 0)
        self._current.touch()
        self._generation, self._size = live, size
        return self._current

    def rewrite(self) -> "Rewrite":
        """A new copy of the ledger to write (``Rewrite``), which replaces it only at ``commit``."""
        self._writer()
        return Rewrite(self)

    def _writer(self) -> None:
        if self.reader:
            raise RuntimeError("a reader of another gateway's ledger never writes it")


class _Unwritten(Exception):
    """A write failed: ``durable`` of its rows are on disk and fsynced (None: an earlier write's file still is not, so
    nothing more counts), ``written`` of them are in the files."""

    def __init__(self, durable: int | None, written: int, error: BaseException) -> None:
        super().__init__(str(error))
        self.durable, self.written, self.error = durable, written, error


def previs_work_s(doc: Mapping[str, Any], params: Mapping[str, Any]) -> float:
    """The seconds a ``previs.render`` call works on one 3XL sandbox: 6 to begin, then each frame it draws by its pixels
    and samples. Measured 23 Dec 2026 on tier ``built``, a kitchen at 1080x1920: 25 s for one frame at 24 samples and 19.1
    for each further one; 12 samples took 0.68 of that on a big VM. ``lit`` agrees (film 3: 240 frames at 960x540 in 954 to
    1,011 s, 1,150 by this); ``clay`` and ``fast`` are not measured and are counted by their samples alike. The frames are
    ``worker/previs.py``'s ``prepare``'s: every one, or each shot's first, middle and last, and those the call names.
    ``guides`` draws every frame of every shot once more at the same size and samples; a shot that stands still draws
    fewer, which is not looked for here: it counts too much, never too little."""
    wide, high = doc.get("resolution") or (960, 540)
    render, named, count = params.get("render") or "keys", {int(f) for f in params.get("frames") or ()}, 0
    for shot in doc["shots"]:
        first, last = int(shot["frame_in"]), int(shot["frame_out"])
        inside = {f for f in named if first <= f <= last}
        if render == "all":
            count += max(0, last - first + 1)
        else:
            count += len(inside | ({first, (first + last) // 2, last} if render == "keys" else set()))
        if params.get("guides"):
            count += max(0, last - first + 1)
    samples = params.get("samples") or {"clay": 8, "fast": 16}.get(str(params.get("tier") or "clay"), 24)
    return round(6 + count * wide * high / 1e6 * (3.35 + 0.244 * samples), 1)


class AfterLedger(ThreadPoolExecutor):
    """A thread pool whose every task first waits until every ledger row appended before it was submitted is on disk
    (``LedgerFiles.durable``), so an act run there (a machine made, a command sent, a job submitted) never comes before
    the row that records it; a failed write fails the task, as a failed append failed the act before group commit. A
    process fenced from its ledger (``LedgerFiles``, Fencing) runs no act: each task fails ``LEDGER_FENCED``."""

    def __init__(self, files: LedgerFiles, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.files = files

    def submit(self, fn: Callable[..., Any], /, *args: Any, **kwargs: Any) -> Any:
        ready = self.files.durable()

        def after() -> Any:
            ready.result()
            self.files.check_fence()
            return fn(*args, **kwargs)
        return super().submit(after)


class Rewrite:
    """A rewrite of the ledger (``Ledger.compact``): rows written here, then ``commit(read_to)`` copies on the rows
    appended since ``read_to`` and puts the copy in the ledger's place in one step: a renamed file, or a generation's
    done mark. ``discard`` drops it. Its ``write`` is a file's, so a pass copies straight into it."""

    def __init__(self, files: LedgerFiles) -> None:
        self.files = files
        if files.segment_bytes is None:
            self.tmp = files.path.with_name(files.path.name + ".compact")
            self.generation = None
            self._handle = open(self.tmp, "wb")
        else:
            self.tmp = None
            self.generation = files.generation() + 1
            for gen, _n, path in files._segments():   # a rewrite a crash stopped at this number
                if gen == self.generation:
                    path.unlink(missing_ok=True)
            files.segments_dir.mkdir(parents=True, exist_ok=True)
            self._n, self._size = 0, 0
            self._handle = open(files._segment(self.generation, 0), "wb")

    def write(self, data: bytes) -> None:
        if self.generation is not None and self._size > 0 and self._size + len(data) > self.files.segment_bytes:
            self._roll()
        self._handle.write(data)
        if self.generation is not None:
            self._size += len(data)

    def _roll(self) -> None:
        self._handle.flush()
        os.fsync(self._handle.fileno())
        self._handle.close()
        self._n, self._size = self._n + 1, 0
        self._handle = open(self.files._segment(self.generation, self._n), "wb")

    def commit(self, read_to: Mapping[Path, int]) -> None:
        """The rows appended after ``read_to`` copied on, then the copy in the ledger's place, under the writers' lock."""
        files = self.files
        with files.lock:
            files.check_fence()   # a fenced process never puts its copy in the ledger's place
            files._commit_locked()   # the rows still queued are appended rows too
            for path in files.files():
                start = read_to.get(path, 0)
                if not path.exists() or path.stat().st_size <= start:
                    continue
                with open(path, "rb") as f:
                    f.seek(start)
                    for line in f:   # by the line, so a new segment never splits a row
                        self.write(line)
            self._handle.flush()
            os.fsync(self._handle.fileno())
            self._handle.close()
            if self.generation is None:
                os.replace(self.tmp, files.path)
                return
            mark = files.segments_dir / f"g{self.generation:06d}.done"
            with open(mark, "wb") as f:
                f.flush()
                os.fsync(f.fileno())
            files._current, files._generation = None, None
        files.tidy()

    def discard(self) -> None:
        try:
            self._handle.close()
        except OSError:
            pass
        if self.generation is None:
            self.tmp.unlink(missing_ok=True)
            return
        for gen, _n, path in self.files._segments():
            if gen == self.generation:
                path.unlink(missing_ok=True)


class Ledger:
    """``<directory>/receipts.jsonl``, the gateway's ledger file and discipline: a row is on disk and fsynced before
    the act it records (with a group-committing ``LedgerFiles``, the act waits for it: ``LedgerFiles``); a torn last row is tolerated and the row before it still holds what was known.

    The file is only ever read as a stream, one line at a time, never whole into memory (2 Dec 2026: a gateway that read
    its 212 MB ledger whole, three times over, ran out of its 2 GiB before it listened). A start reads it once
    (``preload``): that one pass hands every row to the gateway's own loaders, folds this ledger's kinds for the
    engine's ``load``, and copies every row a compaction keeps as it was into the compaction's file, so ``compact``
    then only writes the folded records it keeps and the rows appended since."""

    def __init__(self, directory: str | Path, kinds: Mapping[str, str] = ENGINE_KINDS, *,
                 scrub: Callable[[bytes], bytes] | None = None, clock: Callable[[], float] = time.time,
                 files: LedgerFiles | None = None) -> None:
        #: Where the rows live (``LedgerFiles``): the gateway passes the one it writes its own kinds to, so both
        #: writers share one layout and one lock (an append and a rewrite's last step never interleave).
        self.files = files or LedgerFiles(directory)
        self.directory = self.files.directory
        self.path = self.files.path
        self.kinds = dict(kinds)
        self.scrub, self.clock = scrub or (lambda raw: raw), clock
        #: What ``preload`` read, for the next ``load`` (the fold) and ``compact`` (the rest of that one pass).
        self._preloaded: dict[str, dict[str, dict[str, Any]]] | None = None
        self._pending: dict[str, Any] | None = None

    def append(self, row: Mapping[str, Any]) -> dict[str, Any]:
        return self.append_many([row])[0]

    def append_many(self, rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
        """Rows written together, with one fsync (a settle's worker, job and call rows)."""
        docs, data = [], b""
        for row in rows:
            if row.get("kind") not in self.kinds:
                raise ValueError(f"this ledger writes {sorted(self.kinds)}")
            doc = {**row, "at": self.clock()}
            docs.append(doc)
            data += self.scrub((json.dumps(doc, separators=(",", ":"), default=str) + "\n").encode())
        self.files.append(data)
        return docs

    def _pass(self, *, visit: Callable[[dict[str, Any]], None] | None = None,
              shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = None,
              fold: bool = True, copy_to: Any = None, compacted: frozenset[str] = frozenset()) -> dict[str, Any]:
        """One pass over the file, a line at a time. Every row, in order, goes to ``visit``; with ``fold`` this ledger's
        kinds are folded by their id (a later row's fields win), ``shape`` applied to a record after each of its rows;
        ``copy_to`` (an open file) receives every row a compaction of the ``compacted`` kinds keeps as it was: every row
        of another kind (never a torn one). A torn last row gets its line ended, so the file stays appendable.
        Returns {folded, rows: rows per (kind, id) of the compacted kinds in the order each first appears, unkeyed: such
        rows with no id, shaped: the (kind, id) whose record ``shape`` changed, end: the offset read to, compacted}."""
        folded: dict[str, dict[str, dict[str, Any]]] = {kind: {} for kind in self.kinds}
        rows: dict[tuple[str, str], int] = {}
        shaped: set[tuple[str, str]] = set()
        unkeyed = 0
        read_to: dict[Path, int] = {}
        for line in self.files.lines(read_to):
            try:
                row = json.loads(line)
            except ValueError:
                continue   # the torn row: the row before it still holds what was known
            kind = row.get("kind") if isinstance(row, dict) else None
            if visit is not None and isinstance(row, dict):
                visit(row)
            field = self.kinds.get(kind) if isinstance(kind, str) else None
            key = row.get(field) if field is not None else None
            if fold and field is not None and isinstance(key, str):
                held = folded[kind].get(key)
                doc = {**held, **row} if held is not None else dict(row)   # never the row ``visit`` holds
                if shape is not None:
                    thin = shape(kind, doc)
                    if thin is not doc:
                        shaped.add((kind, key))
                    doc = thin
                folded[kind][key] = doc
            if kind in compacted and field is not None:
                if isinstance(key, str):
                    rows[(kind, key)] = rows.get((kind, key), 0) + 1
                else:
                    unkeyed += 1
                continue
            if copy_to is not None:
                copy_to.write(line if line.endswith(b"\n") else line + b"\n")
        return {"folded": folded, "rows": rows, "unkeyed": unkeyed, "shaped": shaped, "read_to": read_to,
                "compacted": compacted}

    def scan(self, visit: Callable[[dict[str, Any]], None]) -> None:
        """Every row to ``visit``, in order, one at a time; nothing folded or kept."""
        self._pass(visit=visit, fold=False)

    def preload(self, visit: Callable[[dict[str, Any]], None] | None = None,
                shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = finished_row) -> None:
        """A start's one read (class docstring): ``visit`` gets every row, this ledger's kinds are folded (each record
        ``shape``d as it folds, so a finished call never holds its running-only fields in memory) for the next
        ``load``, and the rows a compaction keeps as they were are copied into its file for the next ``compact``."""
        self.directory.mkdir(parents=True, exist_ok=True)
        self.files.tidy()
        out = self.files.rewrite()
        read = self._pass(visit=visit, shape=shape, copy_to=out, compacted=frozenset(COMPACTED_KINDS & set(self.kinds)))
        self._preloaded = read["folded"]
        self._pending = {**read, "rewrite": out}

    def load(self, shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = None
             ) -> dict[str, dict[str, dict[str, Any]]]:
        """Its kinds folded by id, a later row's fields winning over an earlier one's (a row may carry only what
        changed); other kinds are left alone. What ``preload`` folded, once, else one streamed pass."""
        if self._preloaded is not None:
            folded, self._preloaded = self._preloaded, None
            return folded
        return self._pass(shape=shape)["folded"]

    def compact(self, keep: Mapping[str, set[str]], *,
                shape: Callable[[str, Mapping[str, Any]], Mapping[str, Any]] | None = None) -> int:
        """Rewrite the file with one folded row for each kept record of a ``keep`` kind, dropping that kind's other
        records, and every row of another kind as it was, in order; a record ``shape`` changes is written as shaped.
        Atomic (a temporary file renamed over the ledger); rows appended meanwhile are copied over under the lock
        first. Right after a ``preload`` of the same kinds it writes only the kept records and that tail; else it reads
        the file once, as a stream. Nothing is rewritten when nothing is dropped or shaped. Returns the rows dropped."""
        kinds = frozenset(k for k in keep if k in self.kinds)
        pending, self._pending = self._pending, None
        if pending is None or pending["compacted"] != kinds:
            if pending is not None:
                pending["rewrite"].discard()
            if not self.files.files():
                return 0
            out = self.files.rewrite()
            pending = {**self._pass(shape=shape, copy_to=out, compacted=kinds), "rewrite": out}
        folded, out = pending["folded"], pending["rewrite"]
        dropped = pending["unkeyed"] + sum(n for (kind, key), n in pending["rows"].items() if key not in keep[kind])
        kept = [(kind, key) for kind, key in pending["rows"] if key in keep[kind] and key in folded[kind]]
        if dropped == 0 and not any(k in pending["shaped"] for k in kept):
            out.discard()
            return 0
        for kind, key in kept:
            out.write(json.dumps(folded[kind][key], separators=(",", ":"), default=str).encode() + b"\n")
        out.commit(pending["read_to"])
        return dropped


# -- the records -------------------------------------------------------------------------------------------

@dataclass
class _Call:
    call: RenderCall
    tenant: str
    result: RenderResult
    #: The scope the call belongs to (``upload_scope``), frozen when it is accepted and kept on its ledger row: a session
    #: call's session's, else the call's own (``_caller_scope``). Every read or act by its id or tag, its idempotency
    #: entry and the staging its outputs are kept under name this, never a live lookup, so a call outlives its session.
    scope: str
    parent: str | None = None
    index: int | None = None
    units: int = 0
    gpu: bool = False
    children: list[str] = field(default_factory=list)
    #: A split capture's join child (its ``<call_id>-join``), and on that child, that it is one.
    joiner: str | None = None
    joins: bool = False
    #: A call the engine makes itself, never a caller's: ``world_save``, the ``save`` that follows an ``exec`` of a
    #: world's writing session (module docstring, Worlds in sessions). Its ``parent`` is that exec, so no listing
    #: shows it, and it is never one of the exec's ``children``.
    internal: str | None = None
    #: A call sent to a world (``world_call``) with ``if_version``: at its turn it runs only while the scene is unchanged
    #: since that version (module docstring, Turns).
    if_version: int | None = None
    #: A world writer's scene call (``_world_push``): the head version it was brought up to and what it brought
    #: (``changed``/``added``/``removed``, each left out when empty), named in a render's result (``_world_rendered``).
    brought: tuple[int, dict[str, list[str]]] | None = None
    attempt: int = 1
    handle: TierHandle | None = None
    grants: dict[str, Any] | None = None
    worker_call: dict[str, Any] | None = None
    dispatched_at: float | None = None
    #: A batched call's items now past their unit wait (``_item_room``), whether on a machine or still starting one.
    on_units: int = 0
    #: A shared op's call (module docstring, Machines): the machine it runs on (its name in ``_warm``) and that machine's
    #: sandbox id as its ledger row last recorded it; on a call with items, the machines it has asked for and the
    #: last create that failed outright, and how many did.
    machine: str | None = None
    machine_ref: str | None = None
    #: The seconds its scene file says it will work, where the row's params cannot tell (``_read_scene_work``).
    scene_work: float | None = None
    machines_made: int = 0
    create_error: dict[str, Any] | None = None
    create_failures: int = 0
    #: When this shared batch first paused cold-boot scale-out for a small saturated-warm-seat overflow, or None.
    overflow_since: float | None = None
    #: Azure full (module docstring, Machines): this call's creates refused for room or rate in a row, when it may ask
    #: again (an item's are kept on its parent, which stands in line for it), and since when an item or a shared call
    #: has been refused, which ``LINE_MAX_S`` counts from (a plain call's own ``line_since`` is its accept).
    full_tries: int = 0
    retry_at: float | None = None
    full_since: float | None = None
    cancel_requested: bool = False
    #: The side pool (module docstring, Side pool): this plain call starts on a machine of its own there, holding no
    #: unit; a start the side pool refuses clears it, and the call takes its place in the line for the usual machines.
    side: bool = False
    #: True while this child holds one unit from its non-shared parent's ``on_units`` count (memory only).
    holds_parent_unit: bool = False
    #: The line (module docstring, Admission): whether the call waits there for its first unit, since when, and its
    #: place in arrival order (every accepted call has one, so a running call wanting another unit is ordered too);
    #: and how many of a batch's items wait for a unit now (``_run_items``).
    lined: bool = False
    line_since: float | None = None
    seq: int = 0
    unit_waiters: int = 0
    #: Why the call has stood in line for a unit, in seconds by reason (``HOLD_REASONS``), and the reason found at the
    #: line's last serve with since when (module docstring, Why a call waited). Memory only, written on its rows.
    held: dict[str, float] = field(default_factory=dict)
    hold: tuple[str, float] | None = None
    links: dict[str, tuple[str, str]] = field(default_factory=dict)
    done: asyncio.Event = field(default_factory=asyncio.Event)
    wake: asyncio.Event = field(default_factory=asyncio.Event)
    task: asyncio.Task | None = None

    @property
    def call_id(self) -> str:
        return self.result.call_id

    @property
    def holder(self) -> bool:
        return self.units > 0

    @property
    def wall_deadline(self) -> float | None:
        if self.dispatched_at is None:
            return None
        return self.dispatched_at + self.call.wall_s + (self.grants or {}).get("lead_s", 0)


_MACHINE_TYPE_TO_KIND: dict[str, str] = {mt.machine: kind for kind, mt in MACHINE_TYPES.items()}


def _placed_kind_of(data: Mapping[str, Any] | None) -> str | None:
    """Resolve confirmed machine kind (``cpu``, ``l4``, ``g4``) from ``handle.data``.

    Live GCE writes ``handle.data["placed"] = {"kind": "g4", "type": "g4-standard-48", ...}`` (``tiers/gce.py``);
    older/test shapes may supply ``placed["machine"]``, top-level ``kind``/``machine``, or ``ran_on``.
    """
    if not isinstance(data, Mapping):
        return None
    placed = data.get("placed") if isinstance(data.get("placed"), Mapping) else {}
    for candidate in (placed.get("kind"), placed.get("machine"), data.get("kind"), data.get("machine")):
        if isinstance(candidate, str) and candidate in MACHINE_TYPES:
            return candidate
    mtype = placed.get("type")
    if isinstance(mtype, str) and mtype.strip():
        token = mtype.rsplit("/", 1)[-1].split()[0].lower()
        if token in _MACHINE_TYPE_TO_KIND:
            return _MACHINE_TYPE_TO_KIND[token]
    ran_on = data.get("ran_on")
    if isinstance(ran_on, (list, tuple)) and len(ran_on) >= 2 and isinstance(ran_on[1], str) and ran_on[1].strip():
        token = ran_on[1].split()[0].lower()
        if token in _MACHINE_TYPE_TO_KIND:
            return _MACHINE_TYPE_TO_KIND[token]
    return None


@dataclass
class _Warm:
    name: str
    tenant: str
    image_id: str | None
    cls: str
    sandbox_id: str | None
    handle: dict[str, Any]
    tier: str = "aca"
    held: dict[str, tuple[str, int]] = field(default_factory=dict)
    busy: str | None = None
    idle_since: float | None = None
    tag: str | None = None
    #: Made ahead of its first call (``prepare_worker``) and not taken yet; ``creating`` is the create in flight.
    prepared: bool = False
    creating: asyncio.Task | None = None
    #: A warm state's (module docstring, Warm states): its key, its session id, the seconds its load took, when it
    #: must end, the calls it ran and the seconds it sat idle, which its ledger row keeps.
    state_key: str | None = None
    state_id: str | None = None
    load_s: float | None = None
    deadline: float | None = None
    calls: int = 0
    idle_s: float = 0.0
    #: Whether the state's server takes a render's script (its ready ``versions.scripts``; an image baked before
    #: 8 Dec 2026 says nothing and takes none).
    scripts: bool = False
    #: A state's keep: it is offered to calls until then, the latest moment any of its calls asked for (``now +
    #: keep_warm_s`` at each settle), and deleted after. While a call with items holds it between its items it is
    #: ``busy`` with that call's id (parked, module docstring Warm states), never idle.
    expires: float | None = None
    #: A shared machine (module docstring, Machines): its seats, the items on it now, when it was asked for, and whether
    #: its call gave it up while Azure was still refusing its create. ``busy`` names the call that holds it.
    shared: bool = False
    seats: int = 1
    riders: set[str] = field(default_factory=set)
    asked_at: float | None = None
    abandoned: bool = False
    #: The machine kinds the op it was made for could be given (``OpSpec.machines``: ``cpu``, ``l4``, ``g4``), which the
    #: image a kind boots follows; empty when not known. An idle machine goes only to an op that runs on every one of
    #: them, so a GPU-only op never lands on a CPU machine that lacks its tools (``_idle_machine``).
    machines: tuple[str, ...] = ()
    #: Provisioning and GPU ceiling this worker was created under, so a ``provisioning="spot"`` call never reuses an
    #: idle ``standard`` worker and a ``max_gpu="l4"`` call never reuses an idle G4 worker.
    provisioning: str | None = None
    max_gpu: str | None = None
    #: Confirmed actual machine kind from ``handle.data["placed"]["machine"]`` (``cpu``, ``l4``, ``g4``) once placed.
    placed_kind: str | None = None
    #: For a lazy-maker batch VM (``sandbox_id is None`` and ``creating is None``), the child currently booting it.
    maker: str | None = None
    #: Per-rider packing accounting on this machine (CPU seat units out of ``CPU_SEAT_UNITS``, GPU VRAM GiB, op name,
    #: and exclusive ``gpu_bound`` riders such as EEVEE).
    rider_units: dict[str, int] = field(default_factory=dict)
    rider_vram: dict[str, float] = field(default_factory=dict)
    rider_ops: dict[str, str] = field(default_factory=dict)
    rider_gpu_bound: set[str] = field(default_factory=set)
    #: Dynamic idle hold for cold-boot machines (asymmetric tail vs excess burst drain); None falls back to ``MACHINE_IDLE_S``.
    idle_ttl_s: float | None = None
    #: Cumulative active op seconds measured on this machine (used for work-proportional short-burst tail TTL).
    active_op_s: float = 0.0
    #: Single active idle-expiry sleeper task for this worker (cancelled on claim, drop, or tighter deadline).
    expire_task: asyncio.Task | None = None

    def runs(self, spec: Any) -> bool:
        """Whether this machine can serve ``spec``: every kind it could be is one the op runs on (unknown: none)."""
        return bool(self.machines) and set(self.machines) <= set(spec.machines)

    def matches_policy(self, call: RenderCall) -> bool:
        """Whether this idle/shared worker satisfies ``call``'s ``provisioning`` and ``max_gpu`` guardrails."""
        data = self.handle.get("data") if isinstance(self.handle, Mapping) else None
        placed = data.get("placed") if isinstance(data, Mapping) and isinstance(data.get("placed"), Mapping) else None
        if call.provisioning == "spot":
            prov = (self.provisioning
                    or (placed.get("provisioning") if placed else None)
                    or (data.get("provisioning") if isinstance(data, Mapping) else None))
            if prov == "standard" or prov != "spot":
                return False
        if call.max_gpu == "l4":
            placed_kind = self.placed_kind or _placed_kind_of(data)
            if placed_kind == "g4" or ("g4" in self.machines and self.max_gpu != "l4" and placed_kind != "l4"):
                return False
        return True
    #: Its call gives it back once its items on it end, and seats no new one there (fair share, module docstring,
    #: Admission): its tenant and scope hold more than their share while another waits in line.
    draining: bool = False
    #: The CPU seconds its calls measured (their ``cpu_s``), which its ledger row keeps as ``usage.busy_core_s``; for a
    #: state, its machine's processor seconds as its last call ended, None while none was read (``_settle_warm``).
    busy_core_s: float | None = 0.0

    @property
    def ttl(self) -> float:
        if self.shared:
            return self.idle_ttl_s if self.idle_ttl_s is not None else MACHINE_IDLE_S
        return STATE_TTL_S if self.state_key else WARM_TTL_S

    @property
    def kind(self) -> str:
        """``machine``, ``state`` or ``tree``: which idle cap and which place in the trim order it has."""
        return "machine" if self.shared else "state" if self.state_key else "tree"

    def ends_at(self) -> float | None:
        """When an idle worker stops being offered: a state's ``expires``, any other's ``ttl`` after it went idle."""
        if self.state_key and self.expires is not None:
            return self.expires
        return None if self.idle_since is None else self.idle_since + self.ttl

    def stale(self, now: float) -> bool:
        end = self.ends_at()
        return end is not None and now > end

    def cancel_expire(self) -> None:
        """Cancel any superseded idle-expiry sleeper for this worker."""
        task = self.expire_task
        self.expire_task = None
        if task is not None and not task.done():
            try:
                if task is not asyncio.current_task():
                    task.cancel()
            except RuntimeError:
                task.cancel()

    def end_idle(self, now: float) -> None:
        """The idle stretch since ``idle_since`` is added to ``idle_s``."""
        if self.idle_since is not None:
            self.idle_s += max(0.0, now - self.idle_since)
        self.idle_since = None
        self.cancel_expire()


@dataclass
class _Session:
    request: SessionOpen
    tenant: str
    rec: SessionRecord
    gpu: bool = False
    handle: TierHandle | None = None
    last_activity: float | None = None
    done: asyncio.Event = field(default_factory=asyncio.Event)
    wake: asyncio.Event = field(default_factory=asyncio.Event)
    ready: asyncio.Event = field(default_factory=asyncio.Event)
    task: asyncio.Task | None = None
    #: Its host, its slot's index there and its reserve in GiB (module docstring, Hosts and slots); ``opening`` while
    #: its slot is being started, so a close meanwhile leaves the index to the opener.
    host: "_Host | None" = None
    slot: int | None = None
    memory_gib: int | None = None
    opening: bool = False
    #: The world calls waiting for their turn, in accepted order (module docstring, Turns); memory only, like the session.
    line: list[_Call] = field(default_factory=list)
    #: A world writer's files the live scene holds, path to sha256, once an exec brought it the world's changes
    #: (S5); None while it holds what it loaded. Memory only, like the session.
    held: dict[str, str] | None = None
    #: When its life began, if not at its open: the moment its host, which waited in line, took its unit. Its
    #: ``max_s``, its load deadline and its ``held_s`` count from then. Memory only, like the session.
    started: float | None = None
    #: Whether its host was made in line when the session opened (``open_session``): its life then starts when the host
    #: takes its unit, even if that happens before its open task first looks (``_wait_for_host``).
    lined: bool = False
    #: A ``work`` session's snapshot offer as it goes into ``work/snapshot.json`` (``_snapshot_offer``) and the staging
    #: name of the slot its own snapshot is put in; memory only, like the session.
    offer: dict[str, Any] | None = None
    snapshot_blob: str | None = None
    #: Its world's group (module docstring, Group admission): ``(tenant, scope, base world, group)`` and the group's
    #: ``admission`` as the service read it at open; None for a session on no group's member. ``admitting`` while the
    #: group's limits hold it before it takes a slot or a unit, and since when.
    group: tuple[str, str, str, str] | None = None
    admission: Mapping[str, Any] | None = None
    admitting: bool = False
    admit_since: float | None = None
    #: Its place in arrival order, which orders a group's waiting members.
    seq: int = 0
    #: True while a world write (``_world_saved`` / ``_world_work_saved``) is committing to the world store.
    writing: bool = False

    @property
    def session_id(self) -> str:
        return self.rec.session_id


def _pressure_idle_s() -> float:
    """Idle threshold (seconds) for pressure-driven idle host turnover; 0 disables."""
    raw = os.environ.get("RENDER_SESSION_PRESSURE_IDLE_S")
    if raw is None or not str(raw).strip():
        return float(SESSION_PRESSURE_IDLE_S)
    try:
        return max(0.0, float(raw))
    except ValueError:
        return float(SESSION_PRESSURE_IDLE_S)


@dataclass
class _Host:
    """A machine that runs only session slots of one key (tenant, session scope, image id, class); it holds the unit.
    ``slots`` maps each taken index to its session, ``reserves`` to its GiB; ``fenced`` is None until its first slot
    opened."""
    name: str
    key: tuple[str, str | None, str | None, str]
    tier: str
    budget_gib: int
    asked_at: float
    #: The op its slots run and the priority of the session that asked for it: what its unit is granted for.
    op: str
    priority: str
    #: The group of the session that asked for it (``_Session.group``), which the line's order counts its unit under.
    group: tuple[str, str, str, str] | None = None
    handle: TierHandle | None = None
    #: Since when it waits in the engine's line for its unit (module docstring, Hosts and slots), and its place in
    #: arrival order there; None once it holds its unit.
    lined_since: float | None = None
    seq: int = 0
    task: asyncio.Task | None = None
    fenced: bool | None = None
    #: Its tier's declared ``holds_slots``: False (the local tier) keeps one session on it whatever its fence says.
    holds_slots: bool = True
    first: asyncio.Lock = field(default_factory=asyncio.Lock)
    slots: dict[int, str] = field(default_factory=dict)
    reserves: dict[int, int] = field(default_factory=dict)
    draining: bool = False
    quiet: set[str] = field(default_factory=set)
    #: ``creating`` once its create was asked (before that, a host every session left is dropped with nothing made);
    #: ``gone`` once its delete began; ``evicting`` while pressure-driven idle turnover is closing its sessions.
    creating: bool = False
    gone: bool = False
    evicting: bool = False

    @property
    def max_slots(self) -> int:
        """Maximum session slots this host may carry: 1 if unfenced or the tier does not isolate slots,
        ``SLOTS_MAX_LARGE`` for large hosts (>= ``HOST_LARGE_GIB``), else ``SLOTS_MAX``."""
        if self.fenced is False or not self.holds_slots:
            return 1
        return SLOTS_MAX_LARGE if self.budget_gib + HOST_RESERVE_GIB >= HOST_LARGE_GIB else SLOTS_MAX

    def takes(self, memory_gib: int, now: float) -> bool:
        """Whether a new slot of this reserve may go here now."""
        return (not self.gone and not self.draining and not self.quiet and now - self.asked_at <= STATE_MAX_S
                and len(self.slots) < self.max_slots and sum(self.reserves.values()) + memory_gib <= self.budget_gib)


def _new_id(prefix: str, tenant: str, key: str, request_sha: str) -> str:
    """The same request under the same key gets the same id on every replica."""
    return prefix + hashlib.sha256(f"{tenant}:{key}:{request_sha}".encode()).hexdigest()[:16]


def _replace(result: RenderResult, **changes: Any) -> RenderResult:
    doc = result.to_json()
    doc.update(changes)
    return RenderResult.from_json(doc)



#: The most lines and characters of an op's own output a failed call's message quotes.
TAIL_LINES, TAIL_CHARS = 12, 1200


def worker_phases(parsed: WorkerResult) -> dict[str, Any]:
    """The worker's own four moments from its ``result.json`` (its clock): the driver started, the op started and
    ended, the result written. Kept on the record's ``worker`` so a call's time on its machine splits into start and
    fetch, the op, and filing, beside the handle's create and exit times (11-13: an item held its machine 4.4 s
    beyond its op, and nothing recorded where)."""
    moments = {"started_at": parsed.started_at, "op_started_at": parsed.op_started_at,
               "op_finished_at": parsed.op_finished_at, "finished_at": parsed.finished_at}
    return {key: value for key, value in moments.items() if value is not None}


def output_tail(text: str | None) -> str:
    """The last non-empty lines of what a failed op printed (``WorkerResult.stderr_tail``), at most ``TAIL_LINES`` and
    ``TAIL_CHARS``, joined by `` | `` so the reason stays one line; empty when it printed nothing."""
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()][-TAIL_LINES:]
    return " | ".join(lines)[-TAIL_CHARS:]


def failure_with_reason(op: str, error: Mapping[str, Any] | None) -> dict[str, Any]:
    """A failed call's ``error`` as it is filed: never without a reason. A failure that names no code is
    ``UNKNOWN_OUTCOME``; one with an empty message says which op stopped with which code, so no caller reads a
    failure with a null or blank message (11-13: two calls ended ``RENDER_FAILED`` with none)."""
    error = dict(error or {})
    code = str(error.get("code") or "UNKNOWN_OUTCOME")
    message = str(error.get("message") or "").strip()
    return {**error, "code": code, "message": message or f"{op} stopped {code} and its worker named no reason"}

def _ended_cleanly(state: dict[str, Any] | None) -> bool:
    """Whether a session's server ended by itself, not lost: exit 0, or its own ``{state: ended, reason}``
    (``session_server._end``), which it writes a moment before its process, and so its exit code, is gone."""
    if state is None or state.get("state") != "ended" or state.get("error"):
        return False
    code = state.get("exit_code")
    return str(code) == "0" if code is not None else bool(state.get("reason"))


class Dispatcher:
    def __init__(self, tiers: Mapping[str, Any], staging: Any, ledger: Ledger, ops: Mapping[str, OpSpec], *,
                 tenants: Mapping[str, Tenant], images: Mapping[str, str], max_workers: int = MACHINES,
                 reserved: Callable[[], Mapping[str, int]] | None = None,
                 clock: Callable[[], float] = time.time,
                 poll_interval_s: float = POLL_INTERVAL_S, library: Any = None, worlds: Any = None,
                 carries: Callable[[str], Mapping[str, Any]] = image_carries_of, leases: Any = None,
                 peers: Any = None, training_usd_h: float | None = None,
                 unit_usd_h: Callable[[str], float | None] | None = None, weights: Any = None,
                 side: Any = None) -> None:
        self.tiers, self.staging, self.ledger, self.ops = dict(tiers), staging, ledger, dict(ops)
        #: The side pool (module docstring, Side pool), or None: ``machines`` (how many may run at once), ``fits(spec,
        #: call, hosts, gib, past)``, ``resting()`` and ``label``, the worker labels that send a machine there.
        self.side = side
        #: The most each caller's own script has used (``light.Past``), by the caller and the script's sha256, over the
        #: finished calls this engine still holds when it started and every one since.
        self._scripts: dict[tuple[str, str], light.Past] = {}
        #: The engine's weights store (``weightsets.WeightStore``), or None: ``links(op, ttl_s)`` gives the worker's
        #: call a fresh read link for each file of the sets the op needs. The engine sets it when it was not given.
        self.weights = weights
        self.carries = carries
        #: The render library (``library.store.Library``): ``sign_file(sha256, ttl_s, ref=)`` gives each attempt's library
        #: inputs fresh links, by the hashes frozen at acceptance.
        self.library = library
        #: The world store (``world.Worlds``): ``link(tenant, scope, sha256, ttl_s)`` signs the files of a world a call
        #: or a session loads, by the hashes its accepted request holds, each time they are staged.
        self.worlds = worlds
        #: The store-held leases (``lease.Leases``) that give each top-level call and session one writer among
        #: gateways (module docstring, Several gateways); None for an engine that is the only one (a self-hosted box).
        self.leases = leases
        #: The other gateways' ledgers, read only (``peers.Peers``), folded every ``PEER_REFRESH_S`` off the loop: a
        #: read by id or a listing answers their calls and sessions too, and the sweep spares the machines they name.
        #: None, or no other gateway, reads nothing.
        self.peers = peers
        self._peer_seen: Any = None
        self._peer_calls: dict[str, _Call] = {}
        #: The CPU units the other gateways' live open work holds (``_peer_held``), by the holder's name there: a
        #: top-level call's id, or ``host:<worker>`` for a session host. Admission counts them against ``max_workers``.
        self._peer_units: dict[str, int] = {}
        #: After ``resume``, the one check that settles the open calls whose machines are gone (``_settle_gone``);
        #: a resumed start waits for it, so it never makes a second machine for a call that check settles.
        self._gone_check: asyncio.Task | None = None
        #: Top-level running calls loaded by ``resume()`` that await ``_gone_check`` before creating new machines.
        self._resumed_open: set[str] = set()
        #: The running calls and items that check found on a gone machine and left to be taken over, with why
        #: (module docstring, Takeover); their resumed run (``_continue``) takes each over once.
        self._gone_over: dict[str, str] = {}
        #: The bound on a resumed start (``_resumed_start_s``); None reads it from the tier.
        self.resume_start_s: float | None = None
        self.poll_answer_s: float = POLL_ANSWER_S
        self.start_answer_s: float = START_ANSWER_S
        self.start_cancel_s: float = START_CANCEL_S
        self.cancel_ends_s: float = CANCEL_ENDS_S
        self.settle_answer_s: float = SETTLE_ANSWER_S
        self.tenants = {t.name: t for t in tenants.values()}
        self.images, self.clock, self.poll_interval_s = dict(images), clock, poll_interval_s
        self.max_workers = max_workers
        #: The training ceiling (module docstring, Training): the machine dollars an hour ``training`` may hold at once,
        #: each unit at ``unit_usd_h(op)`` (its op's machine at Spot); None for no ceiling.
        self.training_usd_h, self.unit_usd_h = training_usd_h, unit_usd_h
        #: When the tier's warm spares were last asked for (``_ask_spares``).
        self._spares_at = float("-inf")
        #: The host's ``() -> {priority: units}``: how many units each priority above the lowest keeps from lower ones
        #: now, read at every decision (module docstring, Admission). None reserves nothing.
        self.reserved = reserved
        self._calls: dict[str, _Call] = {}
        #: The top-level calls not settled yet, the only ones the line reads (``_settle`` drops a call from it).
        self._open: dict[str, _Call] = {}
        #: Idempotency keys by (tenant, scope, key): a key reused in another scope names nothing there (``_call_key``).
        self._keys: dict[tuple[str, str, str], str] = {}
        self._sessions: dict[str, _Session] = {}
        #: The worlds a delete is removing now, (tenant, scope, world): a session or call that names one meanwhile is
        #: refused (``mark_deleting``), so none starts between the delete's check of ``world_users`` and its write.
        self._deleting: set[tuple[str, str, str]] = set()
        self._session_keys: dict[tuple[str, str, str], str] = {}
        self._warm: dict[str, _Warm] = {}
        #: Plain calls currently waiting in ``_wait_for_handoff``, keyed by call_id -> (tenant, scope, image, cls, kind).
        self._handoff_waiters: dict[str, tuple[str, str | None, str | None, str, str]] = {}
        #: The session hosts by name (module docstring, Hosts and slots).
        self._session_hosts: dict[str, _Host] = {}
        #: Count of idle session hosts evicted under pool capacity pressure (``_reclaim_idle_sessions``).
        self._turnover_evictions: int = 0
        #: holder id -> (priority, tenant, units, gpu)
        self._held: dict[str, tuple[str, str, int, bool]] = {}
        #: The next accepted call's place in arrival order (module docstring, Admission).
        self._seq = 0
        #: When each ACA holder took its first unit, and the mean seconds a holder keeps its units, measured as each
        #: frees them (None until one has): what ``expected_wait_s`` rests on (``_expected_wait``).
        self._held_since: dict[str, float] = {}
        self._unit_s: float | None = None
        #: The sessions each group admitted inside ``ADMISSION_WINDOW_S``, by group (module docstring, Group admission).
        self._admitted: dict[tuple[str, str, str, str], list[float]] = {}
        self._refusals: list[float] = []
        #: When the drain set by ``drain`` ends (the engine's clock), or None when it is not draining.
        self._drain_until: float | None = None
        #: Notified whenever units free or an item leaves its machine, so a call's waiting items can take them.
        self._room = asyncio.Condition()
        self._tasks: set[asyncio.Task] = set()
        #: The trims started because a new box is about to be made (``_trim_for_create``), which that box's create
        #: waits for (``_trimmed``).
        self._trims: set[asyncio.Task] = set()
        self._evicted_at = clock()
        #: The loop the dispatcher runs on (known from its first task), so a tier thread can reach it.
        self._loop: asyncio.AbstractEventLoop | None = None
        #: When Azure last refused one of our creates, and the delete of an idle worker that refusal started.
        self._refused_at: float | None = None
        self._refusal_drop: asyncio.Task | None = None
        #: When Azure last refused a create for room or rate (``CreateRefused``): the pool is one smaller while fresh.
        self._full_at: float | None = None
        self._full_why: str | None = None
        #: Each machine deleted inside ``UTILIZATION_WINDOW_S``: (deleted_at, its ``usage`` row), for ``load()``.
        self._usage: list[tuple[float, dict[str, Any]]] = []
        #: What the last measured run of a program took (``_note_work``), by tenant, op and the program's bytes.
        self._work_seen: dict[tuple[str, ...], float] = {}
        self._series_seen: dict[tuple[str, ...], tuple[float, ...]] = {}   # ``SERIES_KEPT``
        #: The shared big VMs' rules (``tiers/pool.Rules``), read at each start: None where the engine has none. Set by the gateway.
        self.pool_rules: Callable[[], Any] | None = None
        #: What each program, series or op used alone: (cores of a big VM, GiB or None, seconds) of its last runs (``NEED_KEPT``).
        self._needs_seen: dict[tuple[str, ...], tuple[tuple[float, float | None, float], ...]] = {}
        if "aca" in self.tiers:
            self.tiers["aca"].on_refused = self._refused_from_tier

    # -- what the service reads ---------------------------------------------------------------------------------

    def drain(self, seconds: Any) -> int:
        """Admit no new call or session for ``seconds`` (0 lifts the drain; at most ``DRAIN_MAX_S``): the seconds left."""
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not 0 <= seconds <= DRAIN_MAX_S:
            raise RenderRefusal("BAD_REQUEST", f"a drain is 0 to {DRAIN_MAX_S} seconds")
        self._drain_until = self.clock() + seconds if seconds > 0 else None
        return self.draining_s()

    def draining_s(self) -> int:
        """The seconds the drain has left, 0 when the engine is not draining (an expired drain is lifted here)."""
        if self._drain_until is None:
            return 0
        left = self._drain_until - self.clock()
        if left <= 0:
            self._drain_until = None
            return 0
        return max(1, math.ceil(left))

    def _refuse_drained(self) -> None:
        if self.draining_s():
            self._refuse("RENDER_CAPACITY_FULL", "the render engine is draining for a deploy and takes no new call or "
                         "session now; send it again under the same key after Retry-After", DRAIN_RETRY_S,
                         self._aca_running(), self.max_workers)

    def load(self) -> dict[str, Any]:
        by_priority = {p: {"running": self._held_by(p), "reserve": self._reserve(p)} for p in PRIORITIES}
        return {"running": self._aca_running(), "capacity": self.max_workers, "by_priority": by_priority,
                # every accepted call not settled yet, in line or not: a gateway deploy waits for none (a new revision's
                # resume compacts the ledger and sweeps machines while the old revision still serves)
                "calls_open": len(self._open),
                "in_line": sum(1 for c in self._calls.values() if c.lined) + len(self._lined_hosts()),
                "gpu_busy": self._gpu_busy(), "refused_last_5m": self._recent_refusals(),
                "sessions_open": sum(1 for s in self._sessions.values() if s.rec.open),
                "draining_s": self.draining_s(),
                "hosts": len(self._session_hosts),
                # each tier's declared promise (tiers/base.py ``holds_slots``): sessions of one key share a host
                "shared_hosts": {name: bool(tier.holds_slots) for name, tier in sorted(self.tiers.items())},
                "slots_open": sum(len(h.slots) for h in self._session_hosts.values()),
                "max_slots": {"standard": SLOTS_MAX, "large": SLOTS_MAX_LARGE, "large_gib": HOST_LARGE_GIB},
                "turnover_evictions": self._turnover_evictions,
                "warm_idle": sum(1 for w in self._warm.values() if w.busy is None),
                "states_idle": sum(1 for w in self._warm.values() if w.busy is None and w.state_key),
                "machines_idle": sum(1 for w in self._warm.values() if w.busy is None and w.shared and w.sandbox_id),
                "utilization": self.utilization(self.clock() - UTILIZATION_WINDOW_S, self.clock())}

    def utilization(self, since: float, until: float) -> dict[str, Any]:
        """The machines this engine deleted between ``since`` and ``until`` (module docstring, Meters): their count, the
        seconds they were on, the core-seconds their calls measured, and utilization = busy core-seconds / (cores x
        seconds on); None when no machine ended then. The ``worker`` ledger rows carry the same ``usage`` for any
        window across restarts."""
        self._usage = [(at, row) for at, row in self._usage if at >= self.clock() - UTILIZATION_WINDOW_S]
        rows = [row for at, row in self._usage if since <= at <= until]
        on = sum(row["on_s"] * row["cores"] for row in rows)
        busy = sum(row["busy_core_s"] for row in rows)
        return {"machines": len(rows), "on_s": round(sum(row["on_s"] for row in rows), 3),
                "busy_core_s": round(busy, 3), "utilization": round(busy / on, 4) if on > 0 else None}

    def _usage_row(self, handle: TierHandle, busy_core_s: float | None, spec_cls: str) -> dict[str, Any] | None:
        """A deleted ACA machine's ``usage`` (module docstring, Meters): its cores, the seconds from create to delete,
        and the CPU seconds its calls measured; noted for ``utilization``. None while it is not deleted."""
        tier = self._tier_of(handle)
        cores = resolve_vcpus_from_handle(handle, tier.size(spec_cls).get("vcpu") if tier is not None else None)
        if handle.tier == "batch" or handle.deleted_at is None or handle.created_at is None or not cores:
            return None
        if any(noted.get("sandbox_id") == handle.ref for _, noted in self._usage):
            return None   # this machine's end is counted once
        if is_berth(str(handle.ref)):
            return None   # one of several jobs on its machine, whose one row says it all (``berths.PooledVms``)
        start_s = max(0.0, handle.created_at - float(handle.data.get("asked_at") or handle.created_at))
        row = {"sandbox_id": handle.ref, "cores": cores,
               "on_s": round(max(0.0, handle.deleted_at - handle.created_at) + start_s, 3),
               "busy_core_s": round(busy_core_s or 0.0, 3), **({"start_s": round(start_s, 3)} if start_s else {})}
        self._usage.append((handle.deleted_at, row))
        return row

    def record(self, call_id: str) -> RenderResult:
        """The call's record; an open one with its ``waiting`` (a call accepted into the line says so at once). A call
        another gateway holds is answered as its ledger last said, without ``waiting`` (that gateway's line)."""
        rec = self._read(call_id)
        if rec.result.terminal or call_id not in self._calls:
            return rec.result
        return _replace(rec.result, waiting=self._waiting(rec))

    def holds(self, call_id: str) -> bool:
        """Whether the engine still holds this call (it forgets one ``RETAIN_S`` after it ended)."""
        return call_id in self._calls

    def owner(self, call_id: str) -> tuple[str, str]:
        """The tenant and the scope a call belongs to (``_Call.scope``): a read or a cancel by its id is answered only
        to that tenant in that scope."""
        rec = self._read(call_id)
        return rec.tenant, rec.scope

    def world_renders(self, tenant: str, scope: Any, world_id: str, version: int | None = None, *,
                      match: Callable[[RenderCall], bool] | None = None) -> list[RenderResult]:
        """The top-level calls that loaded this world (one version of it when ``version`` is given), newest first,
        while the engine holds their records; ``match`` narrows them by the call (a recipe step's op and params). A
        render diff also loads a world; it is a measure, so it is left out."""
        scope = scope_of(scope)
        rows = [c.result for c in [*self._calls.values(), *self._peer_records()]
                if c.tenant == tenant and c.parent is None and c.call.world is not None
                and c.call.world.id == world_id and "to" not in c.call.world.sent
                and scope_of(c.call.scope) == scope and (version is None or c.call.world.version == version)
                and (match is None or match(c.call))]
        order = sorted(enumerate(rows), key=lambda row: (row[1].created_at or "", row[0]), reverse=True)
        return [result for _, result in order]

    def list(self, tenant: str, scope: str, tag: str | None, open_only: bool = False) -> list[RenderResult]:
        """The tenant's calls in ``scope`` (``upload_scope``) with ``tag``; open ones only with ``open_only``."""
        return [c.result for c in [*self._calls.values(), *self._peer_records()]
                if c.tenant == tenant and c.parent is None and (tag is None or c.call.tag == tag)
                and (not open_only or not c.result.terminal) and c.scope == scope]

    async def read_output(self, call_id: str, path: str, max_bytes: int) -> bytes | None:
        """The bytes of one staged output of a finished call, read by the engine itself: None when the call holds no
        output by that path, the output is over ``max_bytes``, or its bytes are gone."""
        rec = self._read(call_id)
        out = next((o for o in rec.result.outputs if o.get("path") == path), None)
        blob = ((rec.grants or {}).get("output_blobs") or {}).get(path)
        if out is None or blob is None or int(out.get("bytes") or 0) > max_bytes:
            return None
        return await self.staging.read(blob)

    async def view(self, call_id: str) -> RenderResult:
        """The record with its staging links fresh. Every staging output keeps one read link that expires a day after
        the call finished (at least an hour from now), signed on read and kept until it has under an hour left; the
        record itself holds no link, so every replica writes the same one. A day after the call finished the
        lifecycle rule removes the bytes, so from then on the output says ``expired`` (no read is made to learn it).
        Every link one view needs is signed in one hop."""
        rec = self._read(call_id)
        result = rec.result
        if not result.terminal:
            if call_id not in self._calls:
                return result
            # the item rows are kept as items settle; between settles the rest are read as they are now
            items = self._item_rows(rec) if rec.children else result.items
            return _replace(result, waiting=self._waiting(rec), items=items)
        if not (rec.grants or rec.children):   # a CPU batch's parent holds no grants itself
            return result
        children = [self._read_or_none(item.get("call_id")) for item in result.items]
        holder = (self._read_or_none(rec.joiner) if rec.joiner else None) or rec   # a split capture's are its join's
        owners = [(holder, result.outputs)] + [(c, item.get("outputs") or []) for c, item in zip(children, result.items)
                                               if c is not None and c.grants]
        now, wanted = self.clock(), {}
        for owner, outputs in owners:
            finished = unix_of(owner.result.finished_at) or now
            for out in outputs:
                blob = ((owner.grants or {}).get("output_blobs") or {}).get(out.get("path"))
                link = owner.links.get(out.get("path"))
                if (blob is not None and now - finished < OUTPUT_LINK_S
                        and (link is None or (unix_of(link[1]) or 0) - now < RESIGN_BEFORE_S)):
                    wanted[blob] = int(max(finished + OUTPUT_LINK_S - now, RESIGN_BEFORE_S))
        signed = await self.staging.read_links(wanted)
        rows = [self._fresh(holder, out, signed, now) for out in result.outputs]
        items = []
        for child, item in zip(children, result.items):
            if child is not None and child.grants:
                item = {**item, "outputs": [self._fresh(child, out, signed, now) for out in item.get("outputs") or []]}
            items.append(item)
        return _replace(result, outputs=tuple(rows), items=tuple(items))

    @staticmethod
    def _fresh(rec: _Call, out: Mapping[str, Any], signed: Mapping[str, tuple[str, str]], now: float) -> dict[str, Any]:
        """One output with its link (kept, or just signed), or ``expired`` a day after the call finished."""
        out = dict(out)
        blob = ((rec.grants or {}).get("output_blobs") or {}).get(out.get("path"))
        if blob is None:
            return out
        if now - (unix_of(rec.result.finished_at) or now) >= OUTPUT_LINK_S:
            return {**out, "expired": True}
        if blob in signed:
            rec.links[out["path"]] = signed[blob]
        link = rec.links[out["path"]]
        return {**out, "url": link[0], "expires_at": link[1]}

    async def wait(self, call_id: str, seconds: float) -> RenderResult:
        rec = self._read(call_id)
        seconds = min(max(float(seconds), 0.0), WAIT_MAX_S)
        if call_id not in self._calls:   # another gateway's: its ledger, read again as the reads refresh
            until = self.clock() + seconds
            while not rec.result.terminal and self.clock() < until:
                await asyncio.sleep(min(PEER_REFRESH_S, max(until - self.clock(), 0.0)))
                rec = self._read(call_id)
            return await self.view(call_id)
        if not rec.done.is_set() and seconds > 0:
            try:
                await asyncio.wait_for(rec.done.wait(), seconds)
            except asyncio.TimeoutError:
                pass
        return await self.view(call_id)

    # -- admission ----------------------------------------------------------------------------------------------

    def _aca_running(self) -> int:
        """The CPU units in use across the fleet: this engine's, and those another gateway's live open work holds
        (none it holds itself, such as a call it adopted)."""
        own = sum(h[2] for h in self._held.values() if not h[3])
        return own + sum(units for holder, units in self._peer_units.items()
                         if holder not in self._held and holder not in self._calls)

    def _gpu_busy(self) -> int:
        return sum(h[2] for h in self._held.values() if h[3])

    def _gpu_pending(self) -> int:
        """GPU units granted to calls and sessions whose job is not submitted yet: the tier counts a pool only once it
        exists, so these are the only GPU units it cannot see."""
        pending = 0
        for holder, (_, _, units, gpu) in self._held.items():
            owner = self._calls.get(holder) or self._sessions.get(holder)
            if gpu and owner is not None and owner.handle is None:
                pending += units
        return pending

    def _held_by(self, priority: str) -> int:
        return sum(h[2] for h in self._held.values() if h[0] == priority and not h[3])

    def _reserve(self, priority: str) -> int:
        """The units this priority keeps from lower ones now, as the host's ``reserved()`` names them; the lowest
        priority keeps none, since nothing is below it."""
        if self.reserved is None or priority == PRIORITIES[-1]:
            return 0
        return max(0, int(self.reserved().get(priority, 0)))

    def _grant(self, tenant: Tenant, spec: OpSpec, priority: str, want: int, *, record: bool = True) -> int:
        """How many units (or GPU slots) this call may hold now, at least one, or the refusal."""
        refuse = self._refuse if record else self._refusal
        grant = want
        if tenant.max_running is not None:
            running = sum(h[2] for h in self._held.values() if h[1] == tenant.name)
            if running >= tenant.max_running:
                refuse("RENDER_TENANT_BUSY", f"tenant {tenant.name} holds {running} render workers, its cap",
                       RETRY_AFTER_S, running, tenant.max_running)
            grant = min(grant, tenant.max_running - running)
        if spec.tier == "batch":
            # the nodes the Batch quotas still hold (the tier counts its live pools), less those granted to calls and
            # sessions that have not made their pool yet
            free = self.tiers["batch"].capacity(spec.cls) - self._gpu_pending()
            if free < 1:
                refuse("RENDER_CAPACITY_FULL", f"every GPU node the quotas hold is busy ({self._gpu_busy()} held)",
                       GPU_RETRY_AFTER_S, self._gpu_busy(), self._gpu_busy() + max(0, free))
            return min(grant, free)
        if priority == TRAINING and self.training_usd_h is not None and self.unit_usd_h is not None:
            rate = self.unit_usd_h(spec.name)
            if rate:
                spent = self._training_usd_h_held()
                allowed = int((self.training_usd_h - spent) / rate + 1e-9)
                if allowed < 1:
                    refuse("RENDER_CAPACITY_FULL", f"training holds {spent:.2f} of its {self.training_usd_h:.2f} USD an "
                           f"hour of machines, and one more costs {rate:.2f}", RETRY_AFTER_S, self._held_by(priority),
                           self._held_by(priority))
                grant = min(grant, allowed)
        free = self._pool_free(priority)
        if free < 1:
            refuse("RENDER_CAPACITY_FULL", f"{self._aca_running()} of {self.max_workers} render workers are taken or "
                   f"reserved for priorities above {priority}", RETRY_AFTER_S, self._aca_running(), self.max_workers)
        return min(grant, free)

    def _training_usd_h_held(self) -> float:
        """The machine dollars an hour training calls and session hosts hold now (``unit_usd_h`` of each holder's op)."""
        total = 0.0
        for holder, (priority, _tenant, units, gpu) in self._held.items():
            if priority != TRAINING or gpu:
                continue
            rec, host = self._calls.get(holder), self._session_hosts.get(holder)
            op = rec.call.op if rec is not None else host.op if host is not None else None
            total += units * ((self.unit_usd_h(op) if op is not None else None) or 0.0)
        return total

    def _ask_spares(self) -> None:
        """A unit was granted: the tier's warm spares (``AcaTier.keep_spares``) are asked for, at most every
        ``SPARES_EVERY_S``, with the units C still has free. A tier with no spares ignores it."""
        keep = getattr(self.tiers.get("aca"), "keep_spares", None)
        if keep is None or self.clock() - self._spares_at < SPARES_EVERY_S:
            return
        self._spares_at = self.clock()
        try:
            keep(max(0, self.max_workers - self._aca_running()))
        except Exception:  # noqa: BLE001 - a spare is never a call's failure; the next grant asks again
            pass

    def _pool_free(self, priority: str) -> int:
        """The ACA units this priority may still take: ``C`` less every unit held and the higher priorities' unused
        reserves."""
        higher = PRIORITIES[:PRIORITIES.index(priority)]
        unused = sum(max(0, self._reserve(p) - self._held_by(p)) for p in higher)
        short = self._azure_short() if priority != PRIORITIES[0] else 0   # high-priority admission is exempt
        return self.max_workers - short - self._aca_running() - unused

    def _azure_short(self) -> int:
        """One machine fewer while a create Azure refused for room or rate is fresh (``AZURE_FULL_FRESH_S``), for
        ``normal`` and ``low`` (``_pool_free``). High-priority admission is exempt."""
        return int(self._full_at is not None and self.clock() - self._full_at < AZURE_FULL_FRESH_S)

    def _backing_off(self, rec: _Call) -> bool:
        """Whether the call waits out its wait after Azure refused its create for room or rate (``retry_at``)."""
        return rec.retry_at is not None and self.clock() < rec.retry_at

    def _azure_full(self, rec: _Call, refusal: BaseException | None = None) -> None:
        """Azure refused a create of this call (or of its item) for room or rate: the pool counts one machine fewer
        for a while and the call asks again only after its next wait (``AZURE_FULL_RETRY_S``)."""
        now = self.clock()
        self._full_at = now
        if refusal is not None:
            self._full_why = str(getattr(refusal, "message", None) or refusal)
        if self._backing_off(rec):   # several of its creates refused at once are one refusal: the wait does not jump
            return
        rec.full_tries += 1
        rec.retry_at = now + AZURE_FULL_RETRY_S[min(rec.full_tries, len(AZURE_FULL_RETRY_S)) - 1]
        rec.full_since = rec.full_since or now

    def free(self, priority: str) -> int:
        """The ACA units a call of this priority could take now (``C`` less every unit held, the higher priorities'
        unused reserves and a fresh Azure refusal), never below zero: the fact ``reserve_machines`` answers."""
        return max(0, self._pool_free(priority))

    def can_start(self, tenant: Tenant, priority: str, op: str) -> None:
        """Raise ``CapacityRefusal`` when no unit of this priority can start immediately. This check reserves nothing."""
        spec = self.ops.get(op)
        if spec is None or spec.tier not in self.tiers:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{op} has no tier on this gateway", 503)
        self._refuse_drained()
        self._grant(tenant, spec, priority, 1)

    def _refusal(self, code: str, message: str, retry_after_s: int, running: int, capacity: int) -> None:
        raise CapacityRefusal(code, message, retry_after_s=retry_after_s, running=running, capacity=capacity)

    def _refuse(self, code: str, message: str, retry_after_s: int, running: int, capacity: int) -> None:
        self._count_refusal()
        self._refusal(code, message, retry_after_s, running, capacity)

    def _recent_refusals(self) -> int:
        now = self.clock()
        return sum(1 for t in self._refusals if now - t < REFUSAL_WINDOW_S)

    def _hold(self, holder: str, priority: str, tenant: str, units: int, gpu: bool) -> None:
        if holder not in self._held and not gpu:
            self._held_since[holder] = self.clock()
        self._held[holder] = (priority, tenant, units, gpu)
        if not gpu:
            self._ask_spares()

    def _free(self, holder: str) -> None:
        held = self._held.pop(holder, None)
        since = self._held_since.pop(holder, None)
        if held is not None:
            if since is not None and not held[3]:
                kept = max(0.0, self.clock() - since)
                self._unit_s = kept if self._unit_s is None else (1 - UNIT_S_WEIGHT) * self._unit_s + UNIT_S_WEIGHT * kept
            self._room_changed()

    def _expected_wait(self, ahead: int, priority: str) -> int | None:
        """The seconds a job with ``ahead`` jobs before it in line should wait for its unit: ``ahead + 1`` holders must
        free one, and the machines its priority may use (``C`` less the higher priorities' reserves) free one every
        ``_unit_s / machines`` seconds on average. None until a holder has freed its units since the engine started:
        nothing measured is unknown, never zero."""
        if self._unit_s is None:
            return None
        higher = PRIORITIES[:PRIORITIES.index(priority)]
        machines = max(1, self.max_workers - sum(self._reserve(p) for p in higher))
        return math.ceil((ahead + 1) * self._unit_s / machines)

    def _expected_doc(self, ahead: int, priority: str) -> dict[str, Any]:
        expected = self._expected_wait(ahead, priority)
        basis = ("no machine has freed since the engine started, so the wait is unknown" if expected is None else
                 f"{ahead + 1} holders free a machine; a holder keeps its machines about {round(self._unit_s)} s")
        return {"expected_wait_s": expected, "expected_basis": basis}

    def _room_changed(self) -> None:
        self._spawn_free(self._notify_room())

    async def _notify_room(self) -> None:
        async with self._room:
            self._serve_line(notify=False)   # a freed unit goes to the first in line that may take it, before anyone wakes
            self._room.notify_all()

    # -- the line (module docstring, Admission) -----------------------------------------------------------------

    def _lineable(self, spec: OpSpec, call: RenderCall) -> bool:
        """A call that waits in line when no unit is free: an ACA call, plain or with items, outside a session."""
        return spec.tier == "aca" and not call.session_id

    def _scope_key(self, rec: _Call) -> tuple[str, str | None]:
        return rec.tenant, self._scope(rec.call)

    def _units_by_scope(self) -> dict[tuple[str, str | None], int]:
        """The ACA units each tenant and scope hold now (its calls', and its sessions' hosts under their session
        scope)."""
        held: dict[tuple[str, str | None], int] = {}
        for holder, (_, _, units, gpu) in self._held.items():
            if gpu:
                continue
            owner = self._calls.get(holder)
            if owner is not None:
                key = self._scope_key(owner)
            elif holder in self._session_hosts:
                key = self._session_hosts[holder].key[:2]
            else:
                continue
            held[key] = held.get(key, 0) + units
        return held

    def _scope_units(self, key: tuple[str, str | None]) -> int:
        return self._units_by_scope().get(key, 0)

    def _share_cap(self, priority: str) -> int:
        """Fair share: the most units one tenant and scope may hold while another waits in line, its priority's
        machines (``C`` less the higher priorities' reserves) less one, and never under one."""
        higher = PRIORITIES[:PRIORITIES.index(priority)]
        return max(1, self.max_workers - sum(self._reserve(p) for p in higher) - 1)

    def _open_calls(self) -> list[_Call]:
        return [c for c in self._open.values() if not c.result.terminal]

    def _tenant_full(self, name: str) -> bool:
        """Whether the tenant can take no unit now: it is gone, or its units reach its ``max_running``."""
        tenant = self.tenants.get(name)
        if tenant is None:
            return True
        if tenant.max_running is None:
            return False
        return sum(h[2] for h in self._held.values() if h[1] == name) >= tenant.max_running

    def _lined_scopes(self, calls: Sequence[_Call] | None = None) -> dict[tuple[str, str | None], int]:
        """The calls waiting in line for their first unit, and the session hosts waiting for theirs, that could take
        one (their tenant is under its cap), by tenant and scope: only these hold others to their fair share."""
        lined: dict[tuple[str, str | None], int] = {}
        for c in self._open_calls() if calls is None else calls:
            if c.lined and not c.result.terminal and not c.cancel_requested and not self._tenant_full(c.tenant):
                key = self._scope_key(c)
                lined[key] = lined.get(key, 0) + 1
        for host in self._lined_hosts():   # a session's host waiting for its unit holds others to their share too
            if not self._tenant_full(host.key[0]):
                lined[host.key[:2]] = lined.get(host.key[:2], 0) + 1
        return lined

    @staticmethod
    def _others_in(lined: Mapping[tuple[str, str | None], int], key: tuple[str, str | None]) -> bool:
        return sum(lined.values()) - lined.get(key, 0) > 0

    def _others_lined(self, key: tuple[str, str | None]) -> bool:
        """Whether a call of another tenant and scope that could take a unit waits in line."""
        return self._others_in(self._lined_scopes(), key)

    def _over_share(self, rec: _Call) -> bool:
        """Whether the call's tenant and scope hold more than their fair share while another waits in line."""
        key = self._scope_key(rec)
        return self._others_lined(key) and self._scope_units(key) > self._share_cap(rec.call.priority)

    def _kin_lined(self, rec: _Call) -> bool:
        """Whether another call of this call's tenant and scope, at its priority or higher, waits in line holding no
        unit, or a session host of theirs does (17 Nov 2026: a workspace's short voice call never started behind its
        own batch of shot renders)."""
        key, rank = self._scope_key(rec), PRIORITIES.index(rec.call.priority)
        return (any(c is not rec and c.lined and not c.cancel_requested and self._scope_key(c) == key
                    and PRIORITIES.index(c.call.priority) <= rank for c in self._open_calls())
                or any(h.key[:2] == key and PRIORITIES.index(h.priority) <= rank for h in self._lined_hosts()))

    def _long(self, rec: _Call) -> bool:
        """The express rule (module docstring, Admission): whether the call's finished items average more than
        ``EXPRESS_PIECE_S`` of run time, worker start to finish. No finished item is unknown, never long; the rule is
        off from ``EXPRESS_BELOW`` machines and never applies to GPU calls, whose units are not the ACA pool's.
        Each run is timed on one clock: the worker's own start and finish when it reported both, else the gateway's."""
        if self.max_workers >= EXPRESS_BELOW or not rec.children or rec.gpu:
            return False
        runs = []
        for child in (self._calls.get(i) for i in rec.children):
            if child is None or child.result.state not in ("succeeded", "failed"):
                continue
            phases = (child.result.worker or {}).get("phases") or {}
            began, ended = unix_of(phases.get("started_at")), unix_of(phases.get("finished_at"))
            if began is None or ended is None:
                began, ended = unix_of(child.result.started_at), unix_of(child.result.finished_at)
            if began is not None and ended is not None:
                runs.append(ended - began)
        return bool(runs) and sum(runs) / len(runs) > EXPRESS_PIECE_S

    def _express_holds(self, rec: _Call) -> bool:
        """Whether the express rule keeps this call from one more unit now: it is long, holds at least one, and taking
        another would leave no machine of its pool free."""
        return rec.units > 0 and self._pool_free(rec.call.priority) < 2 and self._long(rec)

    def _express_waits(self, rec: _Call) -> bool:
        """Whether the express rule is the reason this call takes no unit now (its ``waiting`` says so): it is long,
        holds at least one, and exactly one machine of its pool is free. With none free the generic busy text holds."""
        return rec.units > 0 and self._pool_free(rec.call.priority) == 1 and self._long(rec)

    def _kin_batch(self, rec: _Call) -> _Call | None:
        """The batch of this queued call's own tenant and scope that gives it a unit as its next item ends
        (``_kin_lined``), if one runs."""
        key, rank = self._scope_key(rec), PRIORITIES.index(rec.call.priority)
        return next((c for c in self._open_calls() if c is not rec and c.children and c.units > 1 and not c.gpu
                     and self._scope_key(c) == key and PRIORITIES.index(c.call.priority) >= rank), None)

    def _yields(self, rec: _Call) -> bool:
        """Whether a call with items gives a unit back as an item ends: it is over its fair share while another scope
        waits, or it holds more than one unit while a call of its own scope waits in line holding none, or it is long
        and no machine of its pool is free (the express rule). It keeps at least one each way."""
        return self._over_share(rec) or (rec.units > 1 and (
            self._kin_lined(rec) or (self._pool_free(rec.call.priority) < 1 and self._long(rec))))

    def _wants_unit(self, rec: _Call) -> bool:
        """Whether the call stands in line for a unit now: it waits for its first one, or it runs with items waiting
        and every unit it holds busy (a shared call: as many machines as units, fewer than its open items need)."""
        if (rec.parent is not None or rec.result.terminal or rec.cancel_requested or rec.gpu or rec.call.session_id):
            return False
        if rec.lined:
            return True
        if not rec.children or rec.joiner is not None:
            return False
        if self._shares(rec):
            if rec.create_failures >= MACHINE_CREATE_TRIES or not self._waiting_items(rec):
                return False
            open_items = sum(1 for c in rec.children if not self._calls[c].result.terminal and not self._calls[c].side)
            needed = self._batch_machines_needed(self.ops[rec.call.op], rec.call, open_items)
            return len(self._call_machines(rec)) >= rec.units and rec.units < needed
        return rec.unit_waiters > rec.units - rec.on_units and rec.units < self._units_wanted(rec)

    def _units_wanted(self, rec: _Call) -> int:
        """The most units a call with items asks for: one an item, or for a shared row's items on states the machines
        its open items fit on at the row's seats (``_machines_needed``), so a state replaces seats without asking for
        more machines than the shared call did."""
        spec = self.ops[rec.call.op]
        if shares(spec, rec.call.hold_s) and self._on_states(rec):
            open_items = sum(1 for c in rec.children if not self._calls[c].result.terminal and not self._calls[c].side)
            return self._machines_needed(spec, open_items)
        return len(rec.children)

    def _units_by_flow(self) -> tuple[dict[str, int], dict[tuple[str, str, str, str], int]]:
        """The ACA units each tenant holds now, and each group (by its session hosts, ``_Host.group``): the line's
        fair queueing counts these before the scope's (``_line``)."""
        tenants: dict[str, int] = {}
        groups: dict[tuple[str, str, str, str], int] = {}
        for holder, (_, tenant, units, gpu) in self._held.items():
            if gpu:
                continue
            tenants[tenant] = tenants.get(tenant, 0) + units
            host = self._session_hosts.get(holder)
            if host is not None and host.group is not None:
                groups[host.group] = groups.get(host.group, 0) + units
        return tenants, groups

    def _line(self) -> tuple[list[_Call | _Host], dict[tuple[str, str | None], int],
                             dict[tuple[str, str | None], int]]:
        """Every call standing in line for a unit now, and every session host waiting for its unit, in the line's order
        (module docstring, The line: the tier, its priority, highest first; then fair queueing, the fewest units its
        tenant holds now, then its group, then its tenant and scope; then the fewest units the call itself holds, none
        for a host; then arrival), with the units by scope and the lined scopes it was read from. One pass over the
        open calls, the hosts and the held units."""
        calls = self._open_calls()
        units = self._units_by_scope()
        tenants, groups = self._units_by_flow()

        def order(entry: _Call | _Host) -> tuple:
            if isinstance(entry, _Host):
                return (PRIORITIES.index(entry.priority), tenants.get(entry.key[0], 0),
                        groups.get(entry.group, 0) if entry.group is not None else 0, units.get(entry.key[:2], 0), 0,
                        entry.lined_since, entry.seq)
            return (PRIORITIES.index(entry.call.priority), tenants.get(entry.tenant, 0), 0,
                    units.get(self._scope_key(entry), 0), entry.units, unix_of(entry.result.created_at) or 0.0,
                    entry.seq)
        line = sorted([*(c for c in calls if self._wants_unit(c)), *self._lined_hosts()], key=order)
        return line, units, self._lined_scopes(calls)

    def _in_line(self) -> list[_Call | _Host]:
        return self._line()[0]

    def _ahead(self, rec: _Call) -> int:
        """How many jobs stand ahead of this one in line."""
        line = self._in_line()
        return line.index(rec) if rec in line else len(line)

    def _line_grant(self, rec: _Call | _Host, units: Mapping[tuple[str, str | None], int],
                    lined: Mapping[tuple[str, str | None], int]) -> bool:
        """One unit for this call now if the pool and its fair share allow it, with its ledger row (a call leaving the
        line says so on the row, so a restart never puts it back). A call waiting out Azure's refusal of its create
        (``_backing_off``) takes none yet and keeps its place, unless an idle machine it can run on is up, which it then
        takes with the unit (``_claim_idle``). A session host in line takes its unit by
        ``_host_grant``."""
        if isinstance(rec, _Host):
            return self._host_grant(rec, units, lined)
        if self._line_hold(rec, units, lined) is not None:
            return False
        rec.units += 1
        rec.lined = False
        self._claim_idle(rec)
        self._held_until_now(rec)
        self._hold(rec.call_id, rec.call.priority, rec.tenant, rec.units, rec.gpu)
        self.ledger.append({**self._call_row(rec), "units": rec.units})
        return True

    def _may_claim(self, rec: _Call) -> bool:
        """Whether a call in line would run on an idle machine if one fits: a plain shared call on no machine yet, or a
        shared call with items waiting; never one whose worker must be its own (training, reclaimed too often)."""
        return (self._shares(rec) and rec.machine is None and rec.call.priority != TRAINING
                and self._reclaims(rec) < RECLAIMS_TO_ON_DEMAND and (not rec.children or bool(self._waiting_items(rec))))

    def _claim_idle(self, rec: _Call) -> None:
        """A call that leaves the line with a unit takes an idle machine it can run on in the same step, as a call that
        never stood in line does at its submit: until it started, the machine counted beside its unit, over ``C``, and
        the next trim deleted it (21 Dec 2026: all 85 machines freed in 20 minutes of a full line were deleted, nearly
        all within 12 ms, and 21 calls of the same workspace then waited 817 s for new ones)."""
        if not self._may_claim(rec) or (rec.children and len(self._call_machines(rec)) >= rec.units):
            return
        spec = self.ops[rec.call.op]
        warm = self._take_idle_machine(rec, spec, owner=rec.call_id)
        if warm is not None and not rec.children:   # a batch's waiting items take its seats themselves (``_seat``)
            self._add_rider(warm, rec, spec)
            rec.machine = warm.name
            rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})

    def _line_wants(self, warm: _Warm, *, but: _Call | None = None) -> bool:
        """Whether a call in line, other than ``but``, could run on this idle machine."""
        return any(rec is not but and self._wants_unit(rec) and self._may_claim(rec)
                   and self._fits_idle(warm, rec.tenant, rec.call, self.ops[rec.call.op], rec=rec) for rec in self._open_calls())

    def _line_hold(self, rec: _Call, units: Mapping[tuple[str, str | None], int],
                   lined: Mapping[tuple[str, str | None], int]) -> str | None:
        """Why this call in line may not take a unit now (one of ``HOLD_REASONS``), or None when it may. The one
        decision ``_line_grant`` follows; it reads and changes nothing."""
        if self._backing_off(rec) and not (   # an idle machine needs no create, so its wait does not hold it
                self._may_claim(rec) and self._idle_machine(rec.tenant, rec.call, self.ops[rec.call.op], rec=rec) is not None):
            return "AZURE_BACKOFF"
        try:
            free = self._grant(self._tenant(rec.tenant), self.ops[rec.call.op], rec.call.priority, 1, record=False)
        except RenderRefusal as refusal:
            code = getattr(refusal, "code", None)
            return {"RENDER_CAPACITY_FULL": "POOL_FULL", "RENDER_TENANT_BUSY": "RENDER_TENANT_BUSY"}.get(code, "REFUSED")
        key = self._scope_key(rec)
        if free < 1:
            return "POOL_FULL"
        if self._others_in(lined, key) and units.get(key, 0) + 1 > self._share_cap(rec.call.priority):
            return "FAIR_SHARE"
        if self._express_holds(rec):
            return "EXPRESS"
        return None

    def _held_until_now(self, rec: _Call) -> None:
        """Add the seconds since the line's last serve to the reason it found then (``_note_holds``), and clear it."""
        if rec.hold is not None:
            reason, since = rec.hold
            rec.held[reason] = round(rec.held.get(reason, 0.0) + max(0.0, self.clock() - since), 1)
            rec.hold = None

    def _note_holds(self, line: Sequence[_Call | _Host], units: Mapping[tuple[str, str | None], int],
                    lined: Mapping[tuple[str, str | None], int]) -> None:
        """After a serve of the line, each call still in it notes why it took no unit: the seconds since the last serve
        go to the reason found then, and the reason found now holds until the next. A call that could take one but
        stands behind another in line is ``AHEAD_IN_LINE``."""
        now = self.clock()
        standing = {rec.call_id for rec in line if isinstance(rec, _Call)}
        for rec in self._open_calls():
            if rec.hold is not None and rec.call_id not in standing:   # left the line some other way
                self._held_until_now(rec)
        for rec in line:
            if isinstance(rec, _Host) or rec.result.terminal:
                continue
            self._held_until_now(rec)
            rec.hold = (self._line_hold(rec, units, lined) or "AHEAD_IN_LINE", now)

    def _line_seat(self, rec: _Call | _Host) -> bool:
        """A plain shared call in line takes a free seat on its scope's busy machine, as at its submit (``_busy_seat``:
        a seat holds no unit of its own), so it never waits for a whole machine beside a free seat."""
        if isinstance(rec, _Host):
            return False
        spec = self.ops[rec.call.op]
        if not rec.lined or rec.children or rec.machine is not None or not self._shares(rec):
            return False
        seat = self._busy_seat(rec.tenant, rec.call, spec)
        if seat is None:
            return False
        self._add_rider(seat, rec, spec)
        rec.machine = seat.name
        rec.lined = False
        self._held_until_now(rec)
        rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
        self.ledger.append(self._call_row(rec))
        return True

    def _serve_line(self, *, notify: bool = True) -> bool:
        """Every free seat on a busy machine goes to a plain call of its scope waiting in line, then every unit that
        may be granted now goes, one at a time, to the first in line that may take it; the order is read again after
        each, since a grant changes its scope's count. True when any was given; then everyone waiting on room is woken
        (``notify``: a batch's item waiting for the unit its call was just granted), unless the caller does that."""
        given = False
        line, units, lined = self._line()
        for rec in line:
            given = self._line_seat(rec) or given
        while True:
            if given:
                line, units, lined = self._line()
            if not any(self._line_grant(rec, units, lined) for rec in line):
                break
            given = True
        self._note_holds(line, units, lined)
        self._release_idle_states(line)
        self._reclaim_idle_sessions(line)
        if given and notify:
            self._room_changed()
        return given

    def _pool_refuses(self, rec: _Call | _Host) -> bool:
        """Whether the pool itself refuses this call in line a unit now (``RENDER_CAPACITY_FULL`` from ``_grant``): not
        its tenant's ``max_running`` (``RENDER_TENANT_BUSY``), not fair share, which ``_grant`` does not weigh, and not
        a long batch the express rule holds back (``_express_holds``): the unit that frees next stays free for a short
        job rather than going to it, so releasing a state would start it no sooner."""
        if isinstance(rec, _Host):
            tenant, spec, priority = self._tenant(rec.key[0]), self.ops[rec.op], rec.priority
        elif self._express_holds(rec):
            return False
        else:
            tenant, spec, priority = self._tenant(rec.tenant), self.ops[rec.call.op], rec.call.priority
        try:
            self._grant(tenant, spec, priority, 1, record=False)
        except CapacityRefusal as refusal:
            return refusal.code == "RENDER_CAPACITY_FULL"
        except RenderRefusal:
            return False
        return False

    def _state_wanted(self, rec: _Call) -> str | None:
        """The state key a call that holds a unit, or waits in line for its first, and has not started will take: a
        plain call's own, or for a call with items on states the key of its first item still queued with no worker. A
        call in line keeps its scene's idle state too: deleting it would cost that very call a create and a load when
        its unit frees, where it would otherwise start on the state at once."""
        if not (rec.units or rec.lined) or rec.result.terminal:
            return None
        if not rec.children:
            if rec.handle is not None:
                return None
            placed = self._state_place(rec, self.ops[rec.call.op])
            return placed[0] if placed is not None else None
        if not self._on_states(rec):
            return None
        child = next((c for c in (self._calls.get(i) for i in rec.children)
                      if c is not None and c.result.state == "queued" and c.handle is None), None)
        placed = self._state_place(child, self.ops[child.call.op]) if child is not None else None
        return placed[0] if placed is not None else None

    def _release_idle_states(self, line: Sequence[_Call | _Host]) -> None:
        """Idle warm states are the first thing released for a job in line, but only when that release takes a delete
        off a create's path (module docstring, Admission): a call waiting in line for its first unit is refused by the
        pool itself (``_pool_refuses``), and the ACA units held plus the idle workers alive reach ``C``, so the create
        its freed unit makes would have to delete an idle worker first (``_trim_warm``). Then idle states go, oldest
        first, until they no longer reach ``C``; a state a call holding its unit, or waiting in line, is about to take
        (``_state_wanted``) is kept. A call blocked only by its own tenant's cap or by fair share releases nothing, and
        neither does a running batch standing in line for more units (its items may run on states it already has):
        a state holds no unit, so deleting it would start nobody sooner and only cost the next call of its scene a
        load."""
        if not line or not any((isinstance(rec, _Host) or rec.lined) and self._pool_refuses(rec) for rec in line):
            return
        idle = [w for w in self._warm.values() if w.busy is None and w.sandbox_id is not None]
        alive = self._aca_running() + len(idle)
        if alive < self.max_workers:
            return
        wanted = {key for key in (self._state_wanted(rec) for rec in self._open_calls()) if key}
        for warm in sorted((w for w in idle if w.state_key and w.handle and w.state_key not in wanted),
                           key=lambda w: w.idle_since or 0):
            if alive < self.max_workers:
                break
            if self._claim_drop(warm):
                alive -= 1
                self._spawn_free(self._delete_warm(warm))

    @staticmethod
    def _session_idle_for_pressure(sess: _Session, now: float, idle_s: float) -> bool:
        """Whether a session on a host is ready, idle past ``idle_s``, and has no active call, queued turn, or
        world write in progress."""
        return (sess.rec.open and sess.rec.state == "ready" and not sess.opening
                and sess.rec.busy is None and not sess.line and not sess.writing
                and sess.last_activity is not None and now - sess.last_activity >= idle_s)

    @staticmethod
    def _pressure_eviction_error(sess: _Session) -> dict[str, Any]:
        """Structured reopen metadata recorded when an idle session is closed under pool capacity pressure."""
        reopen: dict[str, Any] = {
            "op_family": sess.rec.op_family,
            "compute": sess.rec.compute,
            "op": sess.rec.op,
            "scope": sess.request.scope,
            "tag": sess.rec.tag,
            "image_id": sess.rec.image_id,
        }
        if sess.rec.world is not None:
            reopen["world"] = {
                "id": sess.rec.world["id"],
                "version": sess.rec.world.get("version"),
                **({"scene": sess.rec.world["scene"]} if sess.rec.world.get("scene") is not None else {}),
                "writer": bool(sess.rec.world.get("writer")),
            }
        if sess.rec.snapshot is not None:
            reopen["snapshot"] = {
                "sha256": sess.rec.snapshot.get("sha256"),
                "expires_at": sess.rec.snapshot.get("expires_at"),
            }
        return {
            "code": "SESSION_EVICTED_PRESSURE",
            "message": "this idle session was closed under pool pressure to free a render machine for waiting work; "
                       "reopen on a fresh machine",
            "reopen": reopen,
        }

    def _reclaim_idle_sessions(self, line: Sequence[_Call | _Host]) -> None:
        """Pressure-driven idle session turnover: when a waiting call or session host in line is blocked by pool
        capacity (``RENDER_CAPACITY_FULL``), evict the oldest eligible idle session hosts so their VM units free for
        waiting work. Candidate hosts hold a unit and contain only ready sessions idle for at least
        ``SESSION_PRESSURE_IDLE_S`` with no busy call, queued turn, or active world write. Strict
        1-VM-per-(tenant, scope) isolation is preserved."""
        idle_s = _pressure_idle_s()
        if idle_s <= 0 or not line:
            return
        need = sum(1 for rec in line if (isinstance(rec, _Host) or rec.lined) and self._pool_refuses(rec))
        if need <= 0:
            return
        evicting = sum(1 for h in self._session_hosts.values() if h.evicting)
        need -= evicting
        if need <= 0:
            return
        now = self.clock()
        candidates: list[tuple[float, float, _Host]] = []
        for host in self._session_hosts.values():
            if host.gone or host.evicting or host.lined_since is not None or host.name not in self._held or not host.slots:
                continue
            open_sessions = [self._sessions[sid] for sid in host.slots.values()
                             if sid in self._sessions and self._sessions[sid].rec.open]
            if not open_sessions or any(not self._session_idle_for_pressure(sess, now, idle_s) for sess in open_sessions):
                continue
            last_active = max(sess.last_activity for sess in open_sessions if sess.last_activity is not None)
            candidates.append((last_active, host.asked_at, host))
        candidates.sort(key=lambda item: (item[0], item[1]))
        for _, _, host in candidates[:need]:
            was_draining = host.draining
            host.draining = True
            host.evicting = True
            self._spawn_free(self._evict_idle_host(host, was_draining))

    async def _evict_idle_host(self, host: _Host, was_draining: bool) -> None:
        """Close every idle session on ``host`` with ``SESSION_EVICTED_PRESSURE`` so its VM deletes and frees its unit."""
        idle_s = _pressure_idle_s()
        now = self.clock()
        try:
            if host.gone or idle_s <= 0:
                return
            targets = [self._sessions[sid] for sid in list(host.slots.values())
                       if sid in self._sessions and self._sessions[sid].rec.open]
            if not targets:
                await self._drop_if_empty(host)
                return
            if not all(self._session_idle_for_pressure(sess, now, idle_s) for sess in targets):
                host.draining = was_draining
                return
            self._turnover_evictions += 1
            for sess in targets:
                if sess.rec.open and sess.rec.busy is None and not sess.writing:
                    await self._end_session(sess, "closed", "SESSION_EVICTED_PRESSURE",
                                            self._pressure_eviction_error(sess))
        finally:
            host.evicting = False

    async def _wait_in_line(self, rec: _Call) -> bool:
        """A queued call's wait for its first unit: True once it holds one; False once it settled, cancelled, or
        failed ``RENDER_CAPACITY_FULL`` after ``LINE_MAX_S`` in line."""
        while True:
            async with self._room:
                self._serve_line()
                if not rec.lined:
                    return not rec.result.terminal
                expired = self.clock() - (rec.line_since or self.clock()) >= (rec.call.deadline_s or LINE_MAX_S)
                if not (rec.cancel_requested or expired):
                    try:
                        await asyncio.wait_for(self._room.wait(), LINE_CHECK_S)
                    except asyncio.TimeoutError:
                        pass
                    continue
            rec.lined = False
            if rec.cancel_requested:
                await self._settle_open_items(rec, "cancelled", None)
                await self._settle(rec, "cancelled", None)
            else:
                error = self._line_expired() if rec.call.deadline_s is None else self._deadline_passed(rec)
                if rec.result.attempts:   # it did run once, on a machine that was lost or too small
                    error["message"] = error["message"].replace("nothing ran and nothing", "nothing")
                await self._settle_open_items(rec, "failed", error)
                await self._settle(rec, "failed", error)
            self._room_changed()
            return False

    def _line_expired(self) -> dict[str, str]:
        """The line's capacity failure; when Azure refused a create inside the line's hour, its last refusal is
        named, so a quota that never clears is not hidden behind "busy"."""
        message = (f"this call waited {LINE_MAX_S // 60} minutes in line and no render machine freed "
                   "for it; nothing ran and nothing is charged, so send it again later")
        if self._full_why and self._full_at is not None and self.clock() - self._full_at < LINE_MAX_S:
            message += f" (the last refusal of a machine: {self._full_why[:300]})"
        return {"code": "RENDER_CAPACITY_FULL", "message": message}

    def _deadline_passed(self, rec: _Call) -> dict[str, str]:
        """The failure of a call still in line when its ``limits.deadline_s`` passed: nothing ran."""
        return {"code": "RENDER_DEADLINE_PASSED",
                "message": f"this call waited its deadline of {rec.call.deadline_s} s in line and no render machine "
                           "freed for it; nothing ran and nothing is charged"}

    def _refuse_unreachable(self, call: RenderCall) -> None:
        """``RENDER_DEADLINE_UNREACHABLE`` (HTTP 503) for a call about to join the line whose measured expected wait
        (``_expected_wait``, behind every job in line at its priority or higher) is longer than its
        ``limits.deadline_s``; nothing is accepted. An unmeasured wait never refuses."""
        if call.deadline_s is None:
            return
        rank = PRIORITIES.index(call.priority)
        ahead = sum(1 for entry in self._in_line()
                    if PRIORITIES.index(entry.priority if isinstance(entry, _Host) else entry.call.priority) <= rank)
        expected = self._expected_wait(ahead, call.priority)
        if expected is not None and expected > call.deadline_s:
            self._count_refusal()
            raise RenderRefusal("RENDER_DEADLINE_UNREACHABLE", f"{ahead} jobs are ahead of this call in line and a "
                                f"machine frees about every {round(self._unit_s)} s per holder, so it would wait about "
                                f"{expected} s, past its deadline of {call.deadline_s} s; nothing was accepted",
                                503, details={"expected_wait_s": expected, "ahead": ahead})

    async def _stand_in_line(self, rec: _Call) -> bool:
        """An accepted plain call without a unit stands in line again in its old place: its arrival, with ``LINE_MAX_S``
        still counted from its accept. It leaves the machine it was to share and forgets it, on its row too: that one's
        maker may ask again under the same name, and only a call seated on it anew may run there. True once it holds a
        unit or a seat; False once it settled."""
        seated = self._warm.get(rec.machine) if rec.machine is not None else None
        if seated is not None and seated.shared and rec.call_id in seated.riders:   # cancelled while it still starts
            self._leave_machine(rec, seated)
        rec.handle, rec.dispatched_at = None, None
        rec.machine = rec.machine_ref = None
        rec.lined = True
        rec.line_since = rec.line_since or unix_of(rec.result.created_at) or self.clock()
        rec.result = _replace(rec.result, state="queued", started_at=None,
                              worker={k: v for k, v in rec.result.worker.items() if k != "reused"})
        self.ledger.append({**self._call_row(rec), "units": 0})
        return await self._wait_in_line(rec)

    async def _back_in_line(self, rec: _Call, refusal: CreateRefused | None = None) -> bool:
        """Azure refused the call's create for room or rate (``CreateRefused``; module docstring, Machines): nothing
        was made and no attempt is counted. A plain call gives its unit back and stands in line again in its place
        (its arrival; ``LINE_MAX_S`` still counts from its accept); an item gives its call's unit back and waits for
        one as its call's other items do. Either asks again only after its wait (``AZURE_FULL_RETRY_S``), while the
        pool counts one machine fewer. True once it holds a unit again; False once it settled (cancelled, or failed
        ``RENDER_CAPACITY_FULL`` after ``LINE_MAX_S``)."""
        parent = self._calls.get(rec.parent) if rec.parent is not None else None
        was_side = rec.side
        if was_side:   # the side pool made nothing: Azure did not refuse, so its pool counts no machine fewer
            rec.side = False
        else:
            self._azure_full(parent or rec, refusal)
        rec.handle, rec.dispatched_at = None, None
        rec.result = _replace(rec.result, state="queued", started_at=None)
        if parent is None:
            if rec.units:
                rec.units = 0
                self._free(rec.call_id)
            return await self._stand_in_line(rec)
        rec.full_since = rec.full_since or self.clock()
        self._record(rec)
        if self._shares(parent):
            warm = self._warm.get(rec.machine) if rec.machine else None
            rec.machine = None
            if warm is not None:
                self._remove_rider(warm, rec.call_id)
                if warm.maker == rec.call_id:
                    warm.maker = None
                if warm.sandbox_id is None:
                    self._release_machine(warm)
            self._units_to_machines(parent)
            self._room_changed()
            if await self._seat(parent, rec, self.ops[rec.call.op]) is not None:
                return True
            if parent.cancel_requested:
                await self._settle(rec, "cancelled", None)
            else:
                await self._settle(rec, "failed", dict(parent.create_error or self._line_expired()))
            return False
        return await self._wait_for_parent_unit(parent, rec, since=rec.full_since, give_back_unit=not was_side)

    async def _wait_for_parent_unit(self, parent: _Call, rec: _Call, *, since: float,
                                    give_back_unit: bool) -> bool:
        """Wait until ``rec`` holds one Azure pool unit on its non-shared ``parent`` batch (settling ``rec`` if
        cancelled or ``LINE_MAX_S`` expires). If ``rec.holds_parent_unit`` is True, release that unit first (and return
        it to the pool when ``give_back_unit`` is True). On True, ``parent.on_units`` was incremented and
        ``rec.holds_parent_unit`` is True; on False, neither is held."""
        expired = False
        acquired = False
        async with self._room:
            if rec.holds_parent_unit:
                rec.holds_parent_unit = False
                parent.on_units -= 1
                if give_back_unit and parent.units > parent.on_units:
                    parent.units -= 1
                    if parent.units:
                        self._hold(parent.call_id, parent.call.priority, parent.tenant, parent.units, parent.gpu)
                    else:
                        self._free(parent.call_id)
                    self.ledger.append({**self._call_row(parent), "units": parent.units})
            self._room_changed()
            parent.unit_waiters += 1
            try:
                while not parent.cancel_requested:
                    self._serve_line()
                    if self._item_room(parent):
                        acquired = not parent.cancel_requested
                        break
                    if self.clock() - since >= LINE_MAX_S:
                        expired = True
                        break
                    try:
                        await asyncio.wait_for(self._room.wait(), LINE_CHECK_S)
                    except asyncio.TimeoutError:
                        pass
            finally:
                parent.unit_waiters -= 1
                if acquired:
                    parent.on_units += 1
                    rec.holds_parent_unit = True
        if parent.cancel_requested:
            await self._settle(rec, "cancelled", None)
            return False
        if expired:
            await self._settle(rec, "failed", self._line_expired())
            return False
        return True

    def _give_back(self, rec: _Call, *, yield_share: bool = True) -> None:
        """Fair share: a call with items whose tenant and scope hold more than their share while another waits in line,
        or that holds more than one unit while a call of its own scope waits holding none, or that is long while no
        machine of its pool is free (``_yields``), gives back a unit its items no longer use (an item just ended), so
        the first in line, or a short job yet to come, can take it.

        Whatever the share, a call never holds more units than it has open non-side items (at least one when a non-side
        item remains, for a session call, or for a joined split capture's join step): a unit whose item ended and has
        no item left to take it goes back at once. A unit kept for its parked state alone was held after the state's
        idle keep deleted it (20 Dec 2026: a 9-piece render kept 9 units for 4 minutes after 7 pieces ended and their
        machines were gone, and two calls of another workspace waited 155 s and 107 s behind it)."""
        open_items = sum(1 for c in rec.children
                         if c in self._calls and not self._calls[c].result.terminal and not self._calls[c].side)
        need_min = (0 if (not open_items and not rec.call.session_id
                          and not joined(self.ops[rec.call.op], rec.call.items)) else 1)
        keep = max(need_min, rec.on_units, open_items)
        if rec.units > keep:
            rec.units = keep
        elif yield_share and rec.units > rec.on_units and self._yields(rec):
            rec.units -= 1
        else:
            return
        if rec.units:
            self._hold(rec.call_id, rec.call.priority, rec.tenant, rec.units, rec.gpu)
        else:
            self._free(rec.call_id)
        self.ledger.append({**self._call_row(rec), "units": rec.units})

    # -- the call lifecycle -------------------------------------------------------------------------------------

    def prepare_worker(self, tenant: Tenant, op: str, *, tag: str | None, image_id: str | None = None) -> str | None:
        """Start making the warm worker the tenant's next ``op`` call under ``tag`` will run on, while its caller mints
        that call's links and slots. Only a ``tree`` op on ACA has a worker a call can take; nothing is made when an idle warm
        worker of this tenant, tag, image and class is already there, or when the workers alive fill ``C``. The call
        that takes it waits for the create to finish (``_start``); one that never comes leaves it deleted after
        ``PREPARED_TTL_S``. Returns the worker's name, or None."""
        spec = self.ops.get(op)
        if spec is None or spec.output_rule != "tree" or spec.tier != "aca" or spec.tier not in self.tiers:
            return None
        image = image_id or self.images.get(spec.image)
        now = self.clock()
        for warm in self._warm.values():
            if (warm.busy is None and warm.state_key is None and warm.tenant == tenant.name and warm.tag == tag
                    and warm.image_id == image and warm.cls == spec.cls and warm.runs(spec)
                    and (warm.idle_since is None or now - warm.idle_since <= WARM_TTL_S)):
                return None
        idle = sum(1 for w in self._warm.values() if w.busy is None)
        if self._aca_running() + idle >= self.max_workers:
            return None
        name = spec.worker_name(_new_id("rp_", tenant.name, str(tag), f"{now}:{len(self._warm)}"))
        warm = _Warm(name=name, tenant=tenant.name, image_id=image, cls=spec.cls, sandbox_id=None, handle={},
                     tier=spec.tier, idle_since=now, tag=tag, prepared=True, **self._made_as(spec))
        self._warm[name] = warm
        warm.creating = asyncio.get_running_loop().create_task(self._prepare(warm, spec, tenant))
        self._tasks.add(warm.creating)
        warm.creating.add_done_callback(self._tasks.discard)
        return name

    async def _prepare(self, warm: _Warm, spec: OpSpec, tenant: Tenant) -> None:
        """The prepared worker's create; a failed one leaves the warm set (its call then makes its own worker)."""
        try:
            handle = await self.tiers[spec.tier].prepare(spec, warm.name, tenant=tenant.name, tag=warm.tag,
                                                         image_id=warm.image_id, hosts=self._hosts(tenant, spec))
        except Exception:  # noqa: BLE001 - the call that would have taken it makes its own worker
            if self._warm.get(warm.name) is warm and warm.prepared:
                self._warm.pop(warm.name, None)
            return
        warm.sandbox_id, warm.handle = handle.ref, handle.to_json()
        self.ledger.append({"kind": "worker", **handle.worker_record()})
        self._spawn_free(self._expire_prepared(warm))

    async def _expire_prepared(self, warm: _Warm) -> None:
        await asyncio.sleep(max(0.0, (warm.idle_since or self.clock()) + PREPARED_TTL_S - self.clock()))
        if warm.prepared and warm.busy is None and self._warm.get(warm.name) is warm:
            await self._drop_warm(warm)

    def _ended_before(self, cutoff: float) -> tuple[set[str], set[str]]:
        """The top-level calls (with their items) and the sessions that ended before ``cutoff``."""
        calls, sessions = set(), set()
        for rec in self._calls.values():
            if rec.parent is None and rec.result.terminal and (unix_of(rec.result.finished_at) or cutoff) < cutoff \
                    and (rec.handle is None or rec.handle.held_until is None or rec.handle.deleted_at is not None):
                calls |= {rec.call_id, *rec.children, *([rec.joiner] if rec.joiner else [])}
        calls |= {rec.call_id for rec in self._calls.values() if rec.internal and rec.parent in calls}
        for sess in self._sessions.values():
            if not sess.rec.open and (unix_of(sess.rec.closed_at) or cutoff) < cutoff:
                sessions.add(sess.session_id)
        return calls, sessions

    def evict(self) -> dict[str, int]:
        """Forget every call and session that ended more than ``RETAIN_S`` ago (module docstring, Retention)."""
        self._evicted_at = self.clock()
        calls, sessions = self._ended_before(self._evicted_at - RETAIN_S)
        if self.leases is not None:   # their ended leases and key reservations go with them, off the loop
            gone = [("call", cid, self._call_key(self._calls[cid])) for cid in calls
                    if self._calls[cid].parent is None]
            gone += [("session", sid, self._session_key(self._sessions[sid].tenant, self._sessions[sid].request))
                     for sid in sessions]
            if gone:
                try:
                    asyncio.get_running_loop()
                    self._spawn_free(self._off(self._forget_leases, gone))
                except RuntimeError:
                    pass   # no loop (a start's fold): the next evict on the loop finds none of them, and they lapse
        for call_id in calls:
            self._calls.pop(call_id)
        thin_before = self._evicted_at - THIN_AFTER_S
        for rec in self._calls.values():   # what stays: a finished call without its running-only fields (``finished_row``)
            if rec.result.terminal and (unix_of(rec.result.finished_at) or self._evicted_at) <= thin_before:
                self._thin(rec)
        for session_id in sessions:
            self._sessions.pop(session_id)
        # by what each key names: a session call's scope is its session's, which may be forgotten first
        for key in [k for k, v in self._keys.items() if v in calls]:
            del self._keys[key]
        for key in [k for k, v in self._session_keys.items() if v in sessions]:
            del self._session_keys[key]
        return {"calls": len(calls), "sessions": len(sessions)}

    def _call_key(self, rec: _Call) -> tuple[str, str, str]:
        """An accepted call's idempotency entry: its tenant, the scope it belongs to (``_Call.scope``) and its key, so
        a key reused in another scope names nothing there and tells nothing of this call."""
        return rec.tenant, rec.scope, rec.call.idempotency_key

    @staticmethod
    def _session_key(tenant: str, request: SessionOpen) -> tuple[str, str, str]:
        """A session's idempotency entry: its tenant, the scope it was opened in (``upload_scope``) and its key."""
        return tenant, upload_scope(request.scope), request.idempotency_key

    def accepted(self, tenant: str, scope: Any, idempotency_key: Any) -> RenderCall | None:
        """The accepted call this key already names in this tenant's ``scope``, or None."""
        known = (self._keys.get((tenant, upload_scope(scope), idempotency_key))
                 if isinstance(idempotency_key, str) else None)
        return None if known is None else self._calls[known].call

    def accepted_session(self, tenant: str, scope: Any, idempotency_key: Any) -> SessionOpen | None:
        """The accepted session open this key already names in this tenant's ``scope``, or None."""
        known = (self._session_keys.get((tenant, upload_scope(scope), idempotency_key))
                 if isinstance(idempotency_key, str) else None)
        return None if known is None else self._sessions[known].request

    def known(self, tenant: str, scope: Any, idempotency_key: str, rsha: str) -> str | None:
        """The call this key already names in this tenant's ``scope``, or None; ``IDEMPOTENCY_CONFLICT`` when it names
        another request there."""
        known = self._keys.get((tenant, upload_scope(scope), idempotency_key))
        if known is not None and self._calls[known].result.request_sha256 != rsha:
            raise RenderRefusal("IDEMPOTENCY_CONFLICT", f"{idempotency_key} already names another request", 409)
        return known

    def submit(self, tenant: Tenant, call: RenderCall, *, rsha: str | None = None,
               library: Sequence[Mapping[str, Any]] = ()) -> str:
        """A new call, or the one this key already names. A new call is accepted with the units it can have now; an ACA
        call with none free (or with others already in line) is accepted with none and waits in line (module
        docstring, Admission); a GPU call with no free node, or a tenant at its cap, is a ``CapacityRefusal``. Nothing
        is minted here: the task that dispatches it mints links and slots. ``rsha`` is the request hash when the call
        as sent differs from ``call`` (library refs the engine resolved), and ``library`` the call's library rows,
        frozen on its record."""
        if self.clock() - self._evicted_at >= EVICT_EVERY_S:
            self.evict()
        spec = self.ops.get(call.op)
        if spec is None or spec.tier not in self.tiers:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{call.op} has no tier on this gateway", 503)
        self._refuse_deleting(tenant.name, call.scope, call.world)
        rsha = rsha or request_sha256(call.to_json())
        known = self.known(tenant.name, call.scope, call.idempotency_key, rsha)
        if known is not None:
            return known
        self._refuse_drained()   # a repeated key still answers its call; only a new one waits out the drain
        if spec.join and any("part" in item for item in call.items) \
                and "libx264" not in self.carries(spec.image).get("encoders", ()):
            # a split page capture joins H.264 parts: refused once, before any part starts a machine
            raise RenderRefusal("NOT_IN_IMAGE", f"{call.op} splits into parts joined as H.264, and its image carries "
                                "no H.264 encoder: leave params.seconds out to capture the page whole", 403)
        want = call.item_count if spec.one_use else 1
        if call.items and not call.session_id and reuses(spec, call.hold_s) and not joined(spec, call.items):
            if shares(spec, call.hold_s) or not self._keeps_states(spec, call):
                # a unit is a machine of the call, packed by effective seats and bounded by wave cap on cold-boot tiers
                want = self._batch_machines_needed(spec, call, call.item_count)
        # a call bound to a GPU machine (EEVEE) reuses only confirmed GPU VMs on cold-boot tiers, never unplaced/CPU boxes
        plain = (not call.items and reuses(spec, call.hold_s) and not call.session_id
                 and (not gpu_bound(spec, call.params) or self._cold_boot(spec)))
        lineable = self._lineable(spec, call)
        side = plain and self._side_room(tenant, spec, call)
        # others already in line go first: a new call joins the line behind them (it may still be served at once)
        line_busy = lineable and bool(self._in_line()) and not side
        # idle first: a plain shared call takes an up, idle machine of its tenant, scope, image and class, any op, with a
        # unit of its own; a refused grant falls back to today's busy seat, so this never adds a refusal (Machines)
        idle = self._idle_machine(tenant.name, call, spec) if plain and not line_busy and not side else None
        units = 0
        if idle is not None:
            try:
                units = self._grant(tenant, spec, call.priority, want, record=False)
            except CapacityRefusal:
                idle = None
        # a busy seat holds no unit of its own, so it is taken even while others wait in line
        seat = self._busy_seat(tenant.name, call, spec) if plain and idle is None and not side else None
        lined = False
        if idle is None and seat is None and not side:
            try:
                self._tenant_room(tenant)
                if line_busy:
                    lined = True
                else:
                    units = self._grant(tenant, spec, call.priority, want, record=False)
            except CapacityRefusal as refusal:
                if not lineable or refusal.code != "RENDER_CAPACITY_FULL":
                    self._count_refusal()
                    raise
                lined = True
        if lined:
            self._refuse_unreachable(call)
        call_id = _new_id("rc_", tenant.name, call.idempotency_key, rsha)
        rec = self._new_call(call, tenant.name, call_id, rsha, units=units, gpu=spec.tier == "batch",
                             library=tuple(dict(row) for row in library))
        self._seq += 1
        rec.seq = self._seq
        if lined:
            rec.lined, rec.line_since = True, self.clock()
        rec.side = side
        if idle is not None:   # claimed now, so a sibling submitted next cannot take it before this call's worker pick
            idle.end_idle(self.clock())
            idle.idle_ttl_s = None
            idle.busy, idle.seats = call_id, spec.seats
            seat = idle
        if seat is not None:   # a free seat on its scope's busy machine, or the idle machine it claimed (Machines)
            self._add_rider(seat, rec, spec)
            rec.machine = seat.name
            rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
        self._record(rec, first=True)
        self._register(rec)
        if units:
            self._hold(call_id, call.priority, tenant.name, units, rec.gpu)
        for child_id in rec.children:
            self._record(self._calls[child_id], first=True)
        if lined:
            self._serve_line()   # it may be first in line already (a higher priority than every call waiting)
        self._spawn(rec, self._run(rec))
        return call_id

    def _tenant_room(self, tenant: Tenant) -> None:
        """``RENDER_TENANT_BUSY`` when the tenant's units and its calls and session hosts in line already reach its
        ``max_running``."""
        if tenant.max_running is None:
            return
        running = sum(h[2] for h in self._held.values() if h[1] == tenant.name)
        lined = (sum(1 for c in self._open_calls() if c.lined and c.tenant == tenant.name)
                 + sum(1 for h in self._lined_hosts() if h.key[0] == tenant.name))
        if running + lined >= tenant.max_running:
            self._refusal("RENDER_TENANT_BUSY", f"tenant {tenant.name} holds {running} render workers and has {lined} "
                          f"calls or session hosts in line, its cap", RETRY_AFTER_S, running + lined, tenant.max_running)

    def _side_running(self) -> int:
        """Open calls and open batch children currently placed in the side pool (counted against ``side.machines``)."""
        total = 0
        for rec in self._open.values():
            if rec.side:
                total += 1
            for child_id in rec.children:
                child = self._calls.get(child_id)
                if child is not None and child.side and not child.result.terminal:
                    total += 1
        return total

    def _side_room(self, tenant: Tenant, spec: OpSpec, call: RenderCall) -> bool:
        """Whether a plain call or batch item starts in the side pool (module docstring, Side pool): the pool is named, rests from no
        refusal and has a machine free, and the call holds nothing a machine keeps (no hold, world, session or warm
        state), brings no slots of its own (they can be written once, so it could not go on elsewhere), pins no image, runs on a CPU machine and fits the pool's machine and image (``side.fits``)."""
        side = self.side
        if side is None or not side.machines or spec.tier != "aca" or call.hold_s or call.world is not None \
                or call.session_id or call.slots is not None or call.image_id or self._keeps_states(spec, call) or side.resting():
            return False
        if self._side_running() >= side.machines:
            return False
        try:
            return bool(side.fits(spec, call, self._hosts(tenant, spec), self._cpu_gib(spec),
                                  self._scripts.get(self._script_key(tenant.name, call) or ("", ""))))
        except Exception:  # noqa: BLE001 - a pool that cannot judge takes nothing; the call goes the usual way
            return False

    @staticmethod
    def _script_key(tenant: str, call: RenderCall) -> tuple[str, str] | None:
        """The caller's own script (``light``) or Blender scene+settings signature a call runs, or None. The Runtime
        sends every workspace's calls as one tenant, so the caller is the tenant and the call's scope."""
        hashes = {i.name: i.sha256 for i in call.inputs}
        if call.op in ("blender.render", "blender.preview"):
            params = call.params or {}
            scene = {k: hashes[params[k]] for k in ("blend", "script") if isinstance(params.get(k), str) and params[k] in hashes}
            if not scene:
                return None
            fs, fe = params.get("frame_start"), params.get("frame_end")
            start = fs if isinstance(fs, int) and not isinstance(fs, bool) else 1
            end = fe if isinstance(fe, int) and not isinstance(fe, bool) else start
            sig = {"op": call.op, "scene": scene, "engine": str(params.get("engine") or ""),
                   "samples": params.get("samples"), "w": params.get("resolution_x"), "h": params.get("resolution_y"),
                   "frames": max(1, end - start + 1), "denoise": bool(params.get("denoise")),
                   "noise_limit": params.get("noise_limit"), "liquid": bool(params.get("liquid")),
                   "smoke": bool(params.get("smoke"))}
            code = hashlib.sha256(json.dumps(sig, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            return (f"{tenant}/{call.scope or call.tag or ''}", code)
        code = light.code_sha256(call.op, call.params, hashes)
        return (f"{tenant}/{call.scope or call.tag or ''}", code) if code else None

    def _note_script(self, rec: _Call) -> None:
        """What a finished call's own script used, kept for its next call (module docstring, Side pool)."""
        if rec.children or rec.call.op not in (*light.MEASURED_OPS, "blender.render", "blender.preview"):
            return
        key = self._script_key(rec.tenant, rec.call)
        if key is None:
            return
        run = light.past_of(rec.result.meters) if rec.result.state == "succeeded" else None
        if any(row.get("side") for row in rec.result.attempts) or rec.side and rec.result.state == "failed":
            # it did not succeed there, for whatever reason: not again
            run = light.TOO_LARGE
        if run is not None:
            self._scripts[key] = run.with_run(self._scripts.pop(key, None))   # the newest last, so the oldest goes first
            if len(self._scripts) > SCRIPTS_MAX:
                del self._scripts[next(iter(self._scripts))]

    def _count_refusal(self) -> None:
        now = self.clock()
        self._refusals = [t for t in self._refusals if now - t < REFUSAL_WINDOW_S] + [now]

    def _new_call(self, call: RenderCall, tenant: str, call_id: str, rsha: str, *, units: int, gpu: bool,
                  library: tuple[Mapping[str, Any], ...] = ()) -> _Call:
        spec = self.ops[call.op]
        now = iso(self.clock())
        world = None if call.world is None else call.world.record()
        scope = upload_scope(self._caller_scope(call))   # frozen now: the session may be forgotten before the call
        rec = _Call(call=call, tenant=tenant, scope=scope, units=units, gpu=gpu,
                    result=RenderResult(call_id=call_id, op=call.op, op_version=call.op_version,
                                        idempotency_key=call.idempotency_key, state="queued", request_sha256=rsha,
                                        inputs_sha256=inputs_sha256(call), priority=call.priority, tag=call.tag,
                                        session_id=call.session_id, created_at=now, library=library, world=world))
        parts = joined(spec, call.items)   # a split capture's parts write to staging; its join, to the call's slots
        for index in range(len(call.items)):
            child_id = f"{call_id}-i{index}"
            slots = (None if call.slots is None or parts
                     else call.slots[index * spec.slot_count:(index + 1) * spec.slot_count])
            child_call = dc_replace(call, params=call.item_params(index), items=(), slots=slots,
                                    idempotency_key=f"{call.idempotency_key}#i{index}")
            child = _Call(call=child_call, tenant=tenant, scope=scope, parent=call_id, index=index,
                          result=RenderResult(call_id=child_id, op=call.op, op_version=call.op_version,
                                              idempotency_key=child_call.idempotency_key, state="queued",
                                              request_sha256=rsha, inputs_sha256=inputs_sha256(call),
                                              priority=call.priority, tag=call.tag, session_id=call.session_id,
                                              created_at=now, library=library, world=world))
            rec.children.append(child_id)
            self._calls[child_id] = child
        if rec.children:
            rec.result = _replace(rec.result, items=self._item_rows(rec))
        return rec

    def _register(self, rec: _Call) -> None:
        self._calls[rec.call_id] = rec
        if rec.parent is None and not rec.result.terminal:
            self._open[rec.call_id] = rec
        self._keys[self._call_key(rec)] = rec.call_id

    @staticmethod
    def _item_row(child: _Call, overlay: Mapping[str, Any]) -> dict[str, Any]:
        r = child.result
        return {"index": child.index, "call_id": r.call_id, "params": dict(overlay), "state": r.state, "error": r.error,
                "outputs": [dict(o) for o in r.outputs], "exit_code": r.exit_code, "meters": dict(r.meters)}

    def _item_rows(self, parent: _Call) -> tuple[dict[str, Any], ...]:
        """Each item's row. An item is ``running`` from the moment its worker call is minted, and its machine can come
        minutes later: until it has one (its handle) its row says ``queued``. A session's or a GPU call's items have
        no machine of their own to wait for."""
        rows = [self._item_row(self._calls[c], parent.call.items[self._calls[c].index]) for c in parent.children]
        if not parent.call.session_id and not parent.gpu:
            for row, child in zip(rows, parent.children):
                if row["state"] == "running" and self._calls[child].handle is None:
                    row["state"] = "queued"
        return tuple(rows)

    async def cancel(self, call_id: str) -> RenderResult:
        """Asks an open call to stop and returns its record at once (K11): the call's own task sees the request in
        its start, poll and collect loops, deletes the worker and settles ``cancelled``; ``wait`` reads the end. A
        settled call's held worker is deleted now and its state does not change. Idempotent. A call another gateway
        holds is asked to stop through the store (``Leases.ask``): its holder cancels it at its next renewal, and the
        record answered is the one its ledger last showed."""
        if call_id not in self._calls and self.leases is not None:
            theirs = self._read(call_id)
            if not theirs.result.terminal and theirs.parent is None:
                await self._off(self.leases.ask, "call", call_id, "cancel")
            return theirs.result
        rec = self._get(call_id)
        if rec.result.terminal:
            if rec.handle is not None and rec.handle.held_until is not None and rec.handle.deleted_at is None:
                await self._tier(rec).delete(rec.handle)
                rec.result = _replace(rec.result, worker={**rec.result.worker, "deleted_at": iso(rec.handle.deleted_at),
                                                          "held_until": None})
                self._record_worker(rec)
                self._record(rec)
            return rec.result
        if not rec.cancel_requested and rec.parent is None and rec.task is not None:
            self._spawn_free(self._end_cancelled(rec))
        rec.cancel_requested = True
        for child_id in [*rec.children, *([rec.joiner] if rec.joiner else [])]:
            self._calls[child_id].cancel_requested = True
            self._calls[child_id].wake.set()
        rec.wake.set()
        if self._leave_world_line(rec):   # a world call waiting for its turn never runs: it settles cancelled now
            await self._settle_open_items(rec, "cancelled", None)
            await self._settle(rec, "cancelled", None)
            rec.done.set()
        if rec.lined:   # a call in line has nothing running: it settles cancelled now, and leaves the line
            rec.lined = False
            await self._settle_open_items(rec, "cancelled", None)
            await self._settle(rec, "cancelled", None)
        self._room_changed()   # items waiting for a unit or a seat, and the line, see the cancel at once
        return rec.result

    async def _end_cancelled(self, rec: _Call) -> None:
        """Whatever its run waits for, a cancelled call is over ``CANCEL_ENDS_S`` later: its machines are given up, the run is
        stopped, and it settles ``cancelled`` with its items. A run that ended by itself and left its call open gets as long
        again, for whoever stopped it to settle it, and is then settled here unless another gateway has it (``_elsewhere``)."""
        await asyncio.wait({rec.task}, timeout=self.cancel_ends_s)
        while rec.task.done() and not rec.result.terminal:
            await asyncio.sleep(self.cancel_ends_s)
            elsewhere = await self._elsewhere(rec)
            if elsewhere:
                return
            if elsewhere is False:
                break
        if rec.result.terminal:
            return
        # Before the run is stopped: a batch's run, as it ends, leaves its machines idle for the workspace's next call, and on
        # these its work may still run. One still being made is given up by that same end.
        for warm in self._call_machines(rec):
            if warm.sandbox_id is not None and not set(warm.riders) - {rec.call_id, *rec.children}:
                self._retire_machine(warm)
        rec.task.cancel()
        await asyncio.gather(rec.task, return_exceptions=True)
        for part in [*(self._calls[c] for c in rec.children if c in self._calls), rec]:
            if part.handle is not None and part.handle.deleted_at is None and not part.result.terminal:
                self._spawn_free(self._let_go(self._tier(part), part.handle))
        await self._settle_open_items(rec, "cancelled", None)
        await self._settle(rec, "cancelled", None, cancel_error=f"its run had not ended {self.cancel_ends_s:g} s after the cancel")

    async def _elsewhere(self, rec: _Call) -> bool | None:
        """Whether an open call whose run ended here is another gateway's to settle: one holds its lease, or a newer process
        of this gateway has the ledger. None while the store does not say."""
        try:
            await self._off(self._check_ledger_fence)
            lease = await self._off(self.leases.current, "call", rec.call_id) if self.leases is not None else None
        except LedgerFenced:
            return True
        except Exception:  # noqa: BLE001 - asked again
            return None
        return lease is not None and lease.holder != self.leases.holder

    @staticmethod
    async def _let_go(tier: Any, handle: TierHandle) -> None:
        try:
            await tier.cancel(handle)
        except Exception:  # noqa: BLE001, S110 - the next sweep deletes what this could not
            pass

    async def _in_time(self, answer: Any) -> Any:
        """A tier's answer to a settling call, or ``TimeoutError`` after ``SETTLE_ANSWER_S``; a late one is left to itself."""
        asked = asyncio.ensure_future(answer)
        done, _ = await asyncio.wait({asked}, timeout=self.settle_answer_s)
        if done:
            return asked.result()
        asked.add_done_callback(lambda late: late.cancelled() or late.exception())
        raise TimeoutError(f"the tier did not answer in {self.settle_answer_s:g} s")

    async def cancel_tag(self, tenant: str, scope: str, tag: str) -> dict[str, Any]:
        """The tenant's open calls in ``scope`` (``upload_scope``) with this tag cancelled, its sessions of that scope
        with the tag closed, and its warm and held workers whose last call carried the tag deleted, with any render
        worker the tier still lists under the tenant, tag and scope that no open call, session or hold names. A warm worker's
        isolation line is its call's scope, else its tag (``_scope``), so one under this tag belongs to the default
        scope or to a scope named as the tag: only a caller in one of those deletes it. The sweep of boxes nothing
        names deletes and reports only those labelled with this scope (``_scoped``); an unlabelled box is left to the
        engine's own sweep at restart, never to a caller's cancel."""
        def mine(rec: _Call) -> bool:
            return rec.tenant == tenant and rec.call.tag == tag and rec.scope == scope
        open_calls = [c for c in self._calls.values() if mine(c) and c.parent is None and not c.result.terminal]
        batch_jobs = sorted(c.handle.worker for c in self._calls.values()
                            if mine(c) and not c.result.terminal and c.handle is not None and c.handle.tier == "batch")
        cancelled, deleted, closed = [], [], []
        for rec in open_calls:
            await self.cancel(rec.call_id)
            cancelled.append(rec.call_id)
        for sess in list(self._sessions.values()):
            if (sess.tenant == tenant and sess.rec.tag == tag and sess.rec.open
                    and upload_scope(sess.request.scope) == scope):
                await self.close_session(sess.session_id, reason="cancelled")
                closed.append(sess.session_id)
        for rec in list(self._calls.values()):
            if (mine(rec) and rec.handle is not None and rec.handle.held_until is not None
                    and rec.handle.deleted_at is None):
                await self.cancel(rec.call_id)
                deleted.append(rec.handle.worker)
        for warm in list(self._warm.values()):
            if warm.tenant == tenant and warm.tag == tag and warm.busy is None and scope in (UPLOAD_DEFAULT_SCOPE, tag):
                await self._drop_warm(warm)
                deleted.append(warm.name)
        deleted += await self._sweep({"purpose": "render", "tenant": tenant, "tag": tag, "scope": scope},
                                     skip=set(deleted))
        return {"calls_cancelled": cancelled, "workers_deleted": sorted(set(deleted)), "batch_jobs": batch_jobs,
                "sessions_closed": closed}

    async def _read_scene_work(self, rec: _Call, spec: OpSpec, inputs: Sequence[Mapping[str, Any]] | None = None) -> None:
        """What a ``previs.render`` call will work, read from its own scene file: the row's params name neither its shots
        nor its picture size, and its flat estimate sent one still to a big VM. A scene that cannot be read here leaves
        the row's estimate; the worker refuses a bad one in its own words."""
        if spec.name != "previs.render" or rec.scene_work is not None or rec.children:
            return
        name = str(rec.call.params.get("scene"))
        urls = {str(i.get("name")): i.get("url") for i in inputs} if inputs is not None else {i.name: i.url for i in rec.call.inputs}
        try:
            blob = self.staging.blob_of(str(urls[name]), rec.tenant, rec.scope)
            raw = await self.staging.read(blob) if blob is not None else None
            if raw is not None and len(raw) <= SCENE_READ_MAX:
                work = previs_work_s(json.loads(raw), rec.call.params)
                if math.isfinite(work) and work > 0:   # a size of NaN or 1e400 reads as JSON and is no number of seconds
                    rec.scene_work = work
        except Exception:  # noqa: BLE001, S110 - only the choice of a machine rests on it: the row's estimate stands
            pass

    def _work_label(self, rec: _Call, spec: OpSpec) -> dict[str, str]:
        """``{"work_s": seconds}``: what a new machine is estimated to run for this call, which chooses between Azure's
        sandboxes and its big VMs (``tiers/azure_vm.py``). An item's machine runs its batch's items one after another, so
        it counts its share of the batch. A row's estimate allows ``start_s`` for a machine's start, which is no work and is
        left out (45 s: a batch of 31 quick frames counted 127 s and took a VM for 14 s of drawing, 19 Dec 2026). A caller's
        own program goes by what it last measured (``_note_work``), an edited one by its series (``_series``), and by a guess until either has run (``_measured_work``); a previs
        goes by its scene (``_read_scene_work``). Empty where the row cannot estimate these params."""
        batch = self._calls.get(rec.parent) if rec.parent else None
        recs = [self._calls[c] for c in batch.children if c in self._calls] if batch is not None else [rec]
        calls = [r.call for r in recs]
        seconds = [spec.estimate_s(call.params) for call in calls]
        seconds = [None if s is None else max(0.0, s - spec.estimate.start_s) for s in seconds]
        seconds = [s if (read := getattr(r, "scene_work", None)) is None else read for s, r in zip(seconds, recs)]
        seconds = [s if s is None or getattr(r, "scene_work", None) is not None else self._measured_work(rec.tenant, r.call, spec, s)
                   for s, r in zip(seconds, recs)]
        if not seconds or None in seconds:
            return {}
        return {"work_s": str(round(sum(seconds) / min(len(seconds), self.max_workers)))}

    def _need_keys(self, tenant: str, call: RenderCall, spec: OpSpec) -> list[tuple[tuple[str, ...], int]]:
        """Under which names a call's use is kept and looked up, the closest first, each with the runs it takes to speak."""
        program, series = self._program(tenant, call), self._series(tenant, call, spec)
        keys = [(program, 1)] if len(program) >= 3 else []
        if series is not None:
            keys.append((("series", *series), 1))
        if spec.name not in RUNS_CALLER_CODE:
            keys.append((("op", tenant, call.op), NEED_OP_LEAST))
        return keys

    def busy_scopes(self, most: int = 10) -> dict[str, int]:
        """The workspaces with the most calls this process remembers, and how many each."""
        seen: dict[str, int] = {}
        for rec in self._calls.values():
            if rec.parent is None and rec.scope:
                seen[rec.scope] = seen.get(rec.scope, 0) + 1
        return dict(sorted(seen.items(), key=lambda item: -item[1])[:most])

    def _berth_labels(self, rec: _Call, spec: OpSpec) -> dict[str, str]:
        """What a new machine's create asks of the shared big VMs (``tiers/pool.ASKS``): the cores and memory this call is expected
        to use, whether it must be alone, and its scope. Empty while sharing is off or leaves the scope out. A call whose
        attempt ran out of memory beside others (``too_small``) is alone from then on."""
        rules = self.pool_rules() if self.pool_rules is not None else None
        if rules is None or not rules.serves(rec.scope) or rec.call.session_id or rec.gpu:
            return {}
        cores, gib = SEATS_NEED
        if cpu_seat_units(spec, self._cpu_gib(spec), rec.call.params) >= CPU_SEAT_UNITS:
            default_gib = OP_DEFAULT_GIB.get(spec.name, rules.gib)
            cores, gib = float(CPU_SEAT_UNITS), default_gib
            for key, least in self._need_keys(rec.tenant, rec.call, spec):
                runs = self._needs_seen.get(key, ())
                if len(runs) >= least:
                    cores = sum(run[0] for run in runs) / len(runs)
                    known = [run[1] for run in runs if run[1] is not None]
                    gib = max(known) * 1.25 + NEED_SPARE_GIB if known else default_gib
                    wall_s = float(rec.call.wall_s or math.inf)
                    max_alone, max_cores = max(run[2] for run in runs), max(run[0] for run in runs)
                    if ((max_alone > NEED_NEAR_WALL * wall_s and max_cores >= NEED_NEAR_WALL_CORES)
                            or (max_alone > NEED_CLOSE_WALL * wall_s and max_cores >= NEED_NEAR_WALL_CORES / 2)):
                        cores = LARGE_CORES
                    break
        alone = any(row.get("outcome") == "too_small" for row in rec.result.attempts)
        return dict(zip(ASKS, (f"{min(LARGE_CORES, max(0.5, cores)):.1f}", f"{max(2.0, gib):.1f}", "1" if alone else "0", str(rec.scope))))

    def _note_need(self, rec: _Call, spec: OpSpec, *, cut: bool = False) -> None:
        """A call that succeeded leaves what it used for the next of its program, series and op. Cores are its average as a big VM
        would show it: a program that filled a sandbox uses a wider machine by its serial part. What neighbours cost it
        (``lost_s``) is taken off its time first. One its wall ended is said to need every core for all of its time."""
        meters = rec.result.meters or {}
        cpu_s, op_s = meters.get("cpu_s"), meters.get("op_s")
        if cut:
            cores, alone_s = float(LARGE_CORES), float(rec.call.wall_s)
        elif cpu_s and op_s:
            alone_s = max(1.0, float(op_s) - float(meters.get("lost_s") or 0))
            cores, had = float(cpu_s) / alone_s, float(self._cores_held(rec)[0] or CPU_SEAT_UNITS)
            if 10 < cores and had < LARGE_CORES:
                serial = max(0.0, (had / cores - 1) / (had - 1))
                cores = 1 / (serial + (1 - serial) / LARGE_CORES)
        else:
            return
        run = (min(float(LARGE_CORES), max(0.1, cores)), meters.get("memory_peak_gib"), alone_s)
        for key, _ in self._need_keys(rec.tenant, rec.call, spec):
            self._remember(self._needs_seen, key, (*self._needs_seen.get(key, ())[1 - NEED_KEPT:], run))

    @staticmethod
    def _flat_guess(spec: OpSpec) -> bool:
        """Whether the row gives every program a caller brings one unmeasured figure (``sandbox.run``: 60 s a call)."""
        return spec.name in RUNS_CALLER_CODE and spec.estimate.unit == "call" and not spec.estimate.measured

    def _program(self, tenant: str, call: RenderCall) -> tuple[str, ...]:
        """The program a call runs: its tenant, its op and the bytes of the inputs its required params name (a script's
        ``entry``, an encode's source). Its other inputs and its arguments change from call to call and are left out."""
        spec, shas = self.ops[call.op], {i.name: i.sha256 for i in call.inputs}
        named = [shas.get(str(call.params.get(key))) for key, rule in sorted(spec.params.items())
                 if rule.kind == "input" and rule.required]
        return (tenant, call.op, *(sha for sha in named if sha))

    def _series(self, tenant: str, call: RenderCall, spec: OpSpec) -> tuple[str, ...] | None:
        """The series a caller's program belongs to: its tenant, scope and op, the names of the files its params give as
        inputs (a script's ``entry``, a scene's ``blend`` or ``script``), and a digest of any extra input names so unrelated
        workloads sharing a generic entrypoint (e.g. ``run.sh``, ``go.sh``) never poison one another's work or berth
        estimates. None for a row that runs none, or shares its machine."""
        if spec.name not in RUNS_CALLER_CODE or cpu_seat_units(spec) < CPU_SEAT_UNITS:
            return None
        named = [str(call.params[key]) for key, rule in sorted(spec.params.items())
                 if rule.kind == "input" and call.params.get(key)]
        if not named:
            return None
        extras = sorted({inp.name for inp in (getattr(call, "inputs", ()) or ()) if inp.name and inp.name not in named})
        if not extras:
            return (tenant, str(self._scope(call) or ""), call.op, *named)
        sig = hashlib.sha256("\n".join(extras).encode()).hexdigest()[:12]
        return (tenant, str(self._scope(call) or ""), call.op, *named, sig)

    def _measured_work(self, tenant: str, call: RenderCall, spec: OpSpec, guess: float) -> float:
        """The seconds of sandbox work a call is expected to be: what the same program last measured, where the row's own
        figure is a flat guess; else the row's estimate, corrected by how its series came out (``SERIES_KEPT``). A program
        with neither, of a row that leaves its time to the caller, is guessed from that time (``LIMIT_WORK_SHARE``)."""
        if self._flat_guess(spec) and (seen := self._work_seen.get(self._program(tenant, call))) is not None:
            return seen
        came_out = self._series_seen.get(self._series(tenant, call, spec) or (), ())
        if len(came_out) >= SERIES_LEAST:
            return guess * sorted(came_out)[len(came_out) // 2]
        by_limit = self._flat_guess(spec) and spec.default_wall_s is None
        return max(guess, call.wall_s * LIMIT_WORK_SHARE) if by_limit else guess

    def _note_work(self, rec: _Call) -> None:
        """A call that succeeded leaves its measured work for the next call of the same program and of its series: its CPU
        seconds over a sandbox's cores, the time it would take there with every core busy (a big VM's core counts for more,
        ``CORE_SPEED``). So a long program that uses one core stays light. A call its wall ended says nothing of its cores, only that the work
        is more than the wall: it counts as that much, or the next try goes to the same small machine and ends the same way
        (17 of 99 such calls came within two hours of one alike, 21 to 26 Dec 2026). A restart reads it back from the ledger (``resume``)."""
        spec, meters = self.ops.get(rec.call.op), rec.result.meters or {}
        cpu_s, cut = meters.get("cpu_s"), (getattr(rec.result, "error", None) or {}).get("code") == "WALL_EXCEEDED"
        if spec is None or rec.children or not (cut or rec.result.state == "succeeded" and cpu_s):
            return
        self._note_need(rec, spec, cut=cut)
        tier = self.tiers.get(spec.tier)
        cores = tier.size(spec.cls).get("vcpu") if tier is not None else None
        if not cores:
            return
        work = float(rec.call.wall_s) if cut else float(cpu_s) * CORE_SPEED.get(str(meters.get("sku") or "").partition(" ")[0], 1.0) / float(cores)
        key, series = self._program(rec.tenant, rec.call), self._series(rec.tenant, rec.call, spec)
        if self._flat_guess(spec) and len(key) >= 3:
            self._remember(self._work_seen, key, work)
        guess = spec.estimate_s(rec.call.params) if series is not None else None
        if guess is not None and guess > spec.estimate.start_s:
            self._remember(self._series_seen, series, (*self._series_seen.get(series, ())[1 - SERIES_KEPT:],
                                                       work / (guess - spec.estimate.start_s)))

    @staticmethod
    def _remember(seen: dict, key: tuple[str, ...], value: Any) -> None:
        """The newest is last, and the oldest is forgotten first."""
        seen.pop(key, None)
        seen[key] = value
        if len(seen) > WORK_SEEN_MAX:
            del seen[next(iter(seen))]

    @staticmethod
    def _scoped(worker: Any, scope: str) -> Any:
        """A box made for one call or session labelled with the scope that call or session belongs to, so a tag
        cancel's sweep in that scope finds it and no other scope's does (``cancel_tag``). A box made ahead of any
        call (a prepared warm worker, a shared machine, a warm state) carries no scope: only the engine's own sweep
        at restart deletes one that nothing names. A box reattached by sandbox id keeps the labels it was made with."""
        return dc_replace(worker, labels={**worker.labels, "scope": scope})

    def _named_workers(self) -> set[str]:
        """Workers an open call, an open session or an unexpired hold names: never deleted by hygiene."""
        now = self.clock()
        names = {c.handle.worker for c in self._calls.values()
                 if c.handle is not None and (not c.result.terminal
                                              or (c.handle.held_until or 0) > now and c.handle.deleted_at is None)}
        names |= {s.handle.worker for s in self._sessions.values() if s.handle is not None and s.rec.open}
        names |= {w.name for w in self._warm.values()} | set(self._session_hosts)
        if self._peer_seen is not None:   # another gateway's open work and kept machines (``peers``)
            names |= self._peer_seen.named
        return names

    # -- the task behind one call -------------------------------------------------------------------------------

    def _spawn(self, rec: Any, coro: Any) -> None:
        self._loop = asyncio.get_running_loop()
        task = self._loop.create_task(coro)
        rec.task = task
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    def _spawn_free(self, coro: Any) -> asyncio.Task | None:
        try:
            self._loop = asyncio.get_running_loop()
            task = self._loop.create_task(coro)
        except RuntimeError:
            coro.close()
            return None
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        return task

    # -- Azure's refusals (module docstring, Machines) ----------------------------------------------------------

    def _refused_from_tier(self) -> None:
        """The tier's ``on_refused``, called from its control thread on each refused create: handed to the loop."""
        loop = self._loop
        if loop is not None and not loop.is_closed():
            loop.call_soon_threadsafe(self._create_refused)

    def _creating_wants(self, warm: _Warm) -> bool:
        """Whether an open non-cancelled shared call currently creating a machine could fall back to this idle machine."""
        for rec in self._open_calls():
            if rec.cancel_requested or not self._shares(rec) or rec.parent is not None or rec.side:
                continue
            if rec.call.priority == TRAINING or self._reclaims(rec) >= RECLAIMS_TO_ON_DEMAND:
                continue
            creating = self._warm.get(rec.machine) if rec.machine else None
            if creating is None or creating.sandbox_id is not None:
                continue
            if self._fits_idle(warm, rec.tenant, rec.call, self.ops[rec.call.op], rec=rec, prefer_vm=False):
                return True
        return False

    def _create_refused(self) -> None:
        """Azure refused one of our creates: Azure, not ``C``, is the limit now, so one idle machine no call in line can
        run on (else one idle warm state) is deleted to make room, one at a time while refusals go on. A ``tree`` warm
        worker is never deleted for it: it holds its caller's tree."""
        self._refused_at = self.clock()
        if self._refusal_drop is not None and not self._refusal_drop.done():
            return
        idle = [w for w in self._warm.values()
                if w.busy is None and w.sandbox_id is not None and w.kind in ("machine", "state")
                and not self._line_wants(w) and not self._creating_wants(w)]
        for warm in sorted(idle, key=lambda w: (w.kind != "machine", w.idle_since or 0)):
            if self._claim_drop(warm):
                self._refusal_drop = self._spawn_free(self._delete_warm(warm))
                return

    def _get(self, call_id: str) -> _Call:
        rec = self._calls.get(call_id)
        if rec is None:
            raise RenderRefusal("CALL_NOT_FOUND", f"no render call {call_id}", 404)
        return rec

    def _read(self, call_id: str) -> _Call:
        """The call to read: this engine's, else another gateway's as its ledger last said (``peers``). Only this
        engine's calls are acted on (``_get``)."""
        rec = self._read_or_none(call_id)
        if rec is None:
            raise RenderRefusal("CALL_NOT_FOUND", f"no render call {call_id}", 404)
        return rec

    def _read_or_none(self, call_id: Any) -> _Call | None:
        rec = self._calls.get(call_id)
        if rec is not None or self._peer_seen is None or not isinstance(call_id, str):
            return rec
        rec = self._peer_calls.get(call_id)
        if rec is None and call_id in self._peer_seen.calls:
            try:
                rec = self._peer_calls[call_id] = self._from_row(self._peer_seen.calls[call_id][1])
            except (KeyError, TypeError, ValueError, RenderRefusal):
                return None
        return rec

    def _peer_records(self) -> list[_Call]:
        """Every call the other gateways' ledgers hold that this engine does not."""
        if self._peer_seen is None:
            return []
        return [rec for cid in self._peer_seen.calls if cid not in self._calls
                and (rec := self._read_or_none(cid)) is not None]

    async def _peer_refresh(self) -> bool:
        """Read the other gateways' ledgers once, off the loop; False when they could not be read (the last read
        stands until the next)."""
        if self.peers is None:
            return False
        try:
            seen = await self._off(self.peers.fold)
            units = await self._off(self._peer_held, seen) if self.leases is not None else {}
        except Exception:  # noqa: BLE001 - the last read stands until the next
            return False
        freed = sum(units.values()) < sum(self._peer_units.values())
        self._peer_seen, self._peer_calls, self._peer_units = seen, {}, units
        if freed:
            self._room_changed()   # another gateway freed machines: the first in line here may take one
        return True

    def _peer_held(self, seen: Any) -> dict[str, int]:
        """The CPU units the other gateways' open work holds (blocking: it reads leases), by the name each is held
        under there: each open top-level call's ``units`` as its last row wrote them, and one unit for each machine
        their open sessions run on. Only work whose lease its own gateway still holds counts, so the rows a stopped
        gateway left open stop counting once its leases lapse (and its work is adopted here)."""
        held: dict[str, int] = {}
        for cid, (holder, row) in seen.calls.items():
            units = int(row.get("units") or 0)
            if (units and row.get("parent") is None and not row.get("gpu")
                    and (row.get("result") or {}).get("state") not in TERMINAL_STATES
                    and self._peer_holds(holder, "call", cid)):
                held[cid] = units
        for sid, (holder, row) in seen.sessions.items():
            worker = (row.get("handle") or {}).get("worker")
            if (worker and not row.get("gpu") and (row.get("record") or {}).get("state") in ("starting", "ready")
                    and self._peer_holds(holder, "session", sid)):
                held[f"host:{worker}"] = 1
        return held

    def _peer_holds(self, holder: str, kind: str, unit: str) -> bool:
        """Whether gateway ``holder`` still holds the unit's lease (blocking), allowing the clocks' ``SKEW_S``."""
        current = self.leases.current(kind, unit)
        return (current is not None and current.holder == holder and not current.released
                and self.clock() < current.until + SKEW_S)

    async def _peer_watch(self) -> None:
        while True:
            if await self._peer_refresh() and self.leases is not None:
                try:
                    await self._adopt_lapsed()
                except Exception:  # noqa: BLE001 - asked again at the next read
                    pass
            await asyncio.sleep(PEER_REFRESH_S)

    def _lapsed(self, kind: str, unit: str, last_at: float) -> bool:
        """Whether another gateway's open unit is left with no writer (blocking): its lease lapsed past the skew
        without being given up or ended, or it was never claimed though its gateway wrote nothing of it for two lease
        lives (a gateway claims at once)."""
        current = self.leases.current(kind, unit)
        now = self.clock()
        if current is None:
            return now - last_at > 2 * self.leases.ttl_s
        return not current.released and now >= current.until + SKEW_S

    async def _adopt_lapsed(self) -> dict[str, int]:
        """Take over the open calls and sessions of a gateway that stopped (module docstring, Several gateways): each
        top-level call whose lease lapsed is copied, with its items, into this engine's ledger and resumed as a
        restart resumes its own (its lease claimed first, which fences the stopped gateway); each such session is
        closed as a restart closes its own, its machine deleted. Nothing older than ``RETAIN_S`` is adopted."""
        seen, adopted = self._peer_seen, {"calls": 0, "sessions": 0}
        cutoff = self.clock() - RETAIN_S
        for cid, (_holder, row) in list(seen.calls.items()):
            result = row.get("result") or {}
            if (cid in self._calls or row.get("parent") is not None or result.get("state") in TERMINAL_STATES
                    or (unix_of(result.get("created_at")) or 0) < cutoff
                    or not await self._off(self._lapsed, "call", cid, float(row.get("at") or 0))):
                continue
            items = [r for _h, r in seen.calls.values() if r.get("parent") == cid]
            try:
                recs = [self._from_row(r) for r in [row, *items]]
            except (KeyError, TypeError, ValueError, RenderRefusal):
                continue
            self.ledger.append_many([{k: v for k, v in r.items() if k != "at"} for r in [row, *items]])
            rec, children = recs[0], recs[1:]
            for child in children:
                self._calls[child.call_id] = child
                if child.joins:
                    rec.joiner = child.call_id
                elif not child.internal:
                    rec.children.append(child.call_id)
                if child.result.terminal:
                    child.done.set()
            rec.children.sort(key=lambda c: self._calls[c].index or 0)
            self._calls[cid], self._open[cid] = rec, rec
            self._keys[self._call_key(rec)] = cid
            self._seq = max(self._seq, rec.seq)
            self._start_resumed(rec)
            adopted["calls"] += 1
        for sid, (_holder, row) in list(seen.sessions.items()):
            record = row.get("record") or {}
            if (sid in self._sessions or record.get("state") not in ("starting", "ready")
                    or not await self._off(self._lapsed, "session", sid, float(row.get("at") or 0))):
                continue
            try:
                sess = self._session_from_row(row)
            except (KeyError, TypeError, ValueError, RenderRefusal):
                continue
            self.ledger.append({k: v for k, v in row.items() if k != "at"})
            self._sessions[sid] = sess
            self._session_keys[self._session_key(sess.tenant, sess.request)] = sid
            closing = (self._restart_delete([sess]) if sess.handle is not None
                       else self._end_session(sess, "closed", "restart", None))
            self._spawn(sess, self._leased("session", sid, lambda s=sess: not s.rec.open, closing,
                                           key=self._session_key(sess.tenant, sess.request),
                                           refuse=lambda error, s=sess: self._end_session(s, "failed", "conflict", error),
                                           elsewhere=lambda s=sess: self._session_settled_elsewhere(s),
                                           asked=lambda what: asyncio.sleep(0)))
            adopted["sessions"] += 1
        return adopted

    def _forget_leases(self, gone: Sequence[tuple[str, str, tuple[str, str, str]]]) -> None:
        """Drop each forgotten unit's lease, ask and key reservation (blocking)."""
        for kind, unit, key in gone:
            try:
                self.leases.forget(kind, unit)
                self.leases.unreserve(kind, *key)
            except Exception:  # noqa: BLE001 - left behind: a settled lease is never claimed again anyway
                continue

    async def _call_settled_elsewhere(self, rec: _Call) -> bool:
        """Another gateway settled this same call (its lease ended): its terminal record, read from that gateway's
        ledger, becomes this copy's, and nothing runs here. False while that record is not readable yet."""
        await self._peer_refresh()
        row = self._peer_seen.calls.get(rec.call_id) if self._peer_seen is not None else None
        result = (row[1].get("result") or {}) if row is not None else {}
        if result.get("state") not in TERMINAL_STATES or rec.result.terminal:
            return rec.result.terminal
        rec.lined = False
        self._open.pop(rec.call_id, None)
        rec.result = RenderResult.from_json(result)
        try:
            self._record(rec)
        finally:
            if rec.holder:
                self._free(rec.call_id)
            rec.done.set()
            self._room_changed()
        return True

    async def _session_settled_elsewhere(self, sess: _Session) -> bool:
        """Another gateway ended this same session (its lease ended): its last record becomes this copy's."""
        await self._peer_refresh()
        row = self._peer_seen.sessions.get(sess.session_id) if self._peer_seen is not None else None
        if row is None or not sess.rec.open:
            return not sess.rec.open
        record = SessionRecord.from_json(row[1]["record"])
        if record.open:
            return False
        await self._end_session(sess, "closed", "elsewhere", None)   # frees what this copy held; it ran nothing
        sess.rec = record
        self._record_session(sess)
        return True

    def _tier(self, rec: _Call) -> Any:
        return self.tiers[self.ops[rec.call.op].tier]

    def _tier_of(self, handle: TierHandle) -> Any:
        """The tier a handle's worker is on, found through its op's row: a handle carries its tier's name, which is
        not the key the tiers are held under. None when the table no longer has the op or the engine has no such tier."""
        spec = self.ops.get(handle.op)
        return self.tiers.get(spec.tier) if spec is not None else None

    def _tenant(self, name: str) -> Tenant:
        tenant = self.tenants.get(name)
        if tenant is None:
            raise RenderRefusal("WORKER_CREATE_FAILED", f"tenant {name} holds no key on this gateway any more", 503)
        return tenant

    async def _run(self, rec: _Call, *, resumed: bool = False, past_wall: bool = False) -> None:
        """A top-level call runs while this gateway holds its lease (``_leased``); its items run inside it."""
        held = self._run_held(rec, resumed=resumed, past_wall=past_wall)
        if rec.parent is None and self.leases is not None:
            await self._leased("call", rec.call_id, lambda: rec.result.terminal, held, key=self._call_key(rec),
                               refuse=lambda error: self._settle(rec, "failed", error),
                               elsewhere=lambda: self._call_settled_elsewhere(rec),
                               asked=lambda what: self.cancel(rec.call_id))
        elif rec.parent is None:
            try:
                await held
            except LedgerFenced:
                return
        else:
            await held

    # -- leases (module docstring, Several gateways) ------------------------------------------------------------

    async def _off(self, fn: Callable[..., Any], *args: Any) -> Any:
        return await asyncio.get_running_loop().run_in_executor(None, fn, *args)

    def _ledger_files(self) -> LedgerFiles | None:
        files = getattr(self.ledger, "files", None)
        return files if isinstance(files, LedgerFiles) else None

    def _check_ledger_fence(self) -> None:
        files = self._ledger_files()
        if files is not None:
            files.check_fence()

    async def _leased(self, kind: str, unit: str, ended: Callable[[], bool], work: Any, *,
                      key: tuple[str, str, str], refuse: Callable[[dict[str, Any]], Any],
                      elsewhere: Callable[[], Any], asked: Callable[[str], Any]) -> None:
        """Run ``work`` (a coroutine) while this gateway holds the unit's lease (module docstring, Several gateways).

        First the unit's idempotency ``key`` (tenant, scope, key) is reserved across gateways: when another gateway
        accepted another unit under it, ``refuse`` settles this one ``IDEMPOTENCY_CONFLICT`` and nothing runs. Then
        the lease is claimed, asked again every ``LEASE_RETRY_S`` while another holds it; when that one settled the
        same unit (the lease ``ended``), ``elsewhere`` takes its end (True once its record was read) and nothing runs
        here. While the work runs the lease is renewed every third of its life, and a request another gateway left
        (``Leases.ask``) is handed to ``asked``. A gateway that loses the lease (fenced) stops the work at once and
        writes nothing more for it; a unit that ended marks its lease ended. A store that cannot answer delays the
        claim and skips a renewal; a lease that lapses meanwhile is lost at the next one."""
        lease = None
        reserved = False
        while lease is None:
            try:
                await self._off(self._check_ledger_fence)
            except LedgerFenced:
                work.close()
                return
            if ended():
                work.close()
                return
            named, settled_there = unit, False
            try:
                if not reserved:
                    named = await self._off(self.leases.reserve, kind, *key, unit)
                    reserved = True
                if named == unit:
                    lease = await self._off(self.leases.claim, kind, unit)
                    if lease is None:
                        current = await self._off(self.leases.current, kind, unit)
                        settled_there = current is not None and current.ended
            except Exception:  # noqa: BLE001 - a store that cannot answer now: ask again
                lease = None
            if named != unit:
                work.close()
                await refuse({"code": "IDEMPOTENCY_CONFLICT",
                              "message": f"{key[2]} already names another request (on another gateway)"})
                return
            if settled_there and await elsewhere():
                work.close()
                return
            if lease is None:
                await asyncio.sleep(LEASE_RETRY_S)
        task = asyncio.ensure_future(work)
        box, fenced = [lease], [False]

        async def renew() -> None:
            while not task.done():
                await asyncio.sleep(self.leases.ttl_s / 3)
                try:
                    await self._off(self._check_ledger_fence)
                except LedgerFenced:
                    fenced[0] = True
                    task.cancel()
                    return
                try:
                    renewed = await self._off(self.leases.renew, box[0])
                except Exception:  # noqa: BLE001 - skipped; the lease still runs to its until
                    continue
                if renewed is None:
                    fenced[0] = True
                    task.cancel()
                    return
                box[0] = renewed
                try:
                    what = await self._off(self.leases.asked, kind, unit)
                except Exception:  # noqa: BLE001 - read again at the next renewal
                    what = None
                if what is not None and not ended():
                    self._spawn_free(asked(what))
        renewer = asyncio.ensure_future(renew())
        try:
            await task
        except LedgerFenced:
            fenced[0] = True
        except asyncio.CancelledError:
            if not fenced[0]:
                raise
        finally:
            renewer.cancel()
            if ended() and not fenced[0]:
                try:
                    files = self._ledger_files()
                    if files is not None:
                        await files.settled()
                        await self._off(files.check_fence)
                    await self._off(self.leases.end, box[0])
                except Exception:  # noqa: BLE001 - a lease left behind lapses by itself
                    pass

    async def _run_held(self, rec: _Call, *, resumed: bool = False, past_wall: bool = False) -> None:
        """Every end settles the call by name. A call with items runs its children over the units it holds."""
        tier = self._tier(rec)
        cancelled = False
        try:
            if rec.call_id in self._resumed_open:
                self._resumed_open.discard(rec.call_id)
                if self._gone_check is not None and not self._gone_check.done():
                    await asyncio.shield(self._gone_check)
                if rec.result.terminal:
                    return
            if rec.lined and not await self._wait_in_line(rec):
                return
            if rec.result.terminal:   # cancelled in line before its task ran
                return
            if rec.children:
                await (self._run_gpu_items(rec) if self._fans_out(rec)
                       else self._run_shared_items(rec) if self._shares(rec) else self._run_items(rec))
            elif past_wall:
                await self._after_wall(rec, tier)
            elif resumed:
                await self._continue(rec, tier)
            else:   # one that stood in line again after an attempt was lost goes on after it, never under its number
                await self._attempts(rec, tier, first=self._next_attempt(rec))
        except asyncio.CancelledError:
            cancelled = True
            raise
        except LedgerFenced:
            raise
        except RenderRefusal as refusal:
            if (rec.side and self.side is not None and not rec.cancel_requested
                    and self._should_rest_side(refusal)):
                self.side.rest()   # transient/infra failure: the next calls go the usual way
            if rec.cancel_requested and rec.handle is None:
                await self._settle_open_items(rec, "cancelled", None)
                await self._settle(rec, "cancelled", None)
            else:
                await self._settle_open_items(rec, "failed", self._failure(refusal))
                await self._settle(rec, "failed", self._failure(refusal))
        except Exception as error:  # noqa: BLE001 - a bug settles the call so nobody waits on it forever
            if rec.side and self.side is not None:
                self.side.rest()
            code = "UNKNOWN_OUTCOME" if rec.handle is not None else "WORKER_CREATE_FAILED"
            doc = {"code": code, "message": f"{type(error).__name__}: {str(error)[:200]}"}
            await self._settle_open_items(rec, "failed", doc)
            await self._settle(rec, "failed", doc)
        finally:
            if not cancelled or rec.result.terminal:
                rec.done.set()

    @staticmethod
    def _should_rest_side(error: BaseException) -> bool:
        """Rest the side pool only on transient/infra failures; deterministic caller errors never rest it."""
        if isinstance(error, RenderRefusal):
            return error.code in SIDE_REST_CODES
        return True

    @staticmethod
    def _failure(refusal: RenderRefusal) -> dict[str, str]:
        doc = refusal.doc()
        if not is_error_code(doc["code"]):
            doc = {"code": "BAD_REQUEST", "message": f"{doc['code']}: {doc['message']}"}
        return doc

    async def _run_items(self, rec: _Call) -> None:
        """The children over the side pool (when eligible, without holding parent Azure units) or the units the call
        holds, then the call settles from theirs. A session call holds none (the session holds the worker), so its
        items run one at a time."""
        if rec.result.state == "queued":
            rec.result = _replace(rec.result, state="running", started_at=iso(self.clock()))
            self._record(rec)
        spec = self.ops[rec.call.op]
        await self._precheck_batch_consent(rec, spec)
        allow_side = not rec.call.session_id and not joined(spec, rec.call.items)
        if allow_side and not rec.cancel_requested:
            self._assign_side_items(rec, spec)
            if any(self._calls[c].side for c in rec.children):
                self._give_back(rec, yield_share=False)
                self._trim_parked(rec)
                self._room_changed()

        async def one(child_id: str) -> None:
            child = self._calls[child_id]
            if child.result.terminal:
                return
            if (not child.side and child.handle is None and child.machine is None and allow_side
                    and not rec.cancel_requested and child.result.state == "queued"
                    and not any(row.get("side") for row in child.result.attempts)):
                if self._side_room(self._tenant(rec.tenant), spec, child.call):
                    child.side = True
                    self._record(child)
                    self._give_back(rec, yield_share=False)
                    self._trim_parked(rec)
                    self._room_changed()
            if not child.side:
                async with self._room:
                    rec.unit_waiters += 1
                    try:
                        self._serve_line()   # this item may stand in line for one more unit (module docstring, Admission)
                        await self._room.wait_for(lambda: self._item_room(rec))
                    finally:
                        rec.unit_waiters -= 1
                    rec.on_units += 1
                    child.holds_parent_unit = True
            try:
                if rec.cancel_requested and not child.result.terminal:
                    await self._settle(child, "cancelled", None)
                    return
                # a running item resumes through _continue whether or not its handle was recorded: _continue
                # re-sends the recorded worker call (the start marker answers it) and never mints again, which
                # would empty the result slot of a worker that finished unwatched (K7)
                resumed = child.result.state == "running"
                await self._run(child, resumed=resumed,
                                past_wall=resumed and child.wall_deadline is not None
                                and self.clock() >= child.wall_deadline + WALL_GRACE_S)
            finally:
                had_unit = child.holds_parent_unit
                if had_unit:
                    child.holds_parent_unit = False
                    rec.on_units -= 1
                self._give_back(rec, yield_share=had_unit)
                self._trim_parked(rec)   # a unit given back takes the state parked on it with it
                self._room_changed()
        await asyncio.gather(*(one(c) for c in rec.children))
        if joined(self.ops[rec.call.op], rec.call.items):
            states = [self._calls[c].result.state for c in rec.children]
            if rec.cancel_requested:
                # a split capture's parts are no output of their own: cancelled before its join, even with every
                # part done (or a part the cancel killed answering failed), the call is cancelled
                await self._settle(rec, "cancelled", None)
                return
            if all(state == "succeeded" for state in states):
                await self._join(rec)
                return
        await self._finish_items(rec)

    def _item_room(self, rec: _Call) -> bool:
        """Whether one more of the call's items may run now: a unit the call holds is free. More units come only from
        the line (``_serve_line``: the call stands there while its items wait), so an item never runs without one,
        even on a call whose first unit was never granted. A session call's items run one at a time in the session; a
        cancelled call's items pass at once and settle cancelled."""
        if rec.cancel_requested:
            return True
        if rec.call.session_id:
            return rec.on_units < 1
        return rec.on_units < rec.units and not self._backing_off(rec)

    def _waiting(self, rec: _Call) -> dict[str, Any] | None:
        """Why an open call's items are not all on a machine yet (module docstring, Batching), or None. An item is on
        its machine once its handle exists; before that it waits for a unit, or it has one and Azure is still
        placing its machine (its worker call was minted, ``dispatched_at``)."""
        items = [self._calls[c] for c in rec.children if c in self._calls] if rec.children else [rec]
        if rec.lined:
            return self._waiting_in_line(rec, len(items))
        if rec.call.session_id or rec.gpu:
            return None
        if rec.children and self._shares(rec):
            return self._waiting_for_seats(rec, items)
        open_items = [c for c in items if not c.result.terminal]
        starting = [c for c in open_items if c.handle is None and c.dispatched_at is not None]
        queued = [c for c in open_items if c.handle is None and c.dispatched_at is None]
        if not starting and not queued:
            return None
        now = self.clock()
        since = min((c.dispatched_at for c in starting), default=None)
        running = sum(1 for c in open_items if c.handle is not None)
        if queued and rec.children:
            code = "RENDER_MACHINES_BUSY"
            if (shares(self.ops[rec.call.op], rec.call.hold_s) and self._on_states(rec)
                    and rec.units >= self._units_wanted(rec)):
                # a shared ML row's items on states: one item at a time on each machine the call asks for, not a
                # machine short (module docstring, Warm states)
                message = (f"{len(queued)} of {len(items)} items wait their turn: this call runs one item at a time on "
                           f"each of its {rec.units} machines, which keep its models loaded; each waiting item starts "
                           "as one ends")
            elif self._express_waits(rec):
                message = (f"{len(queued)} of {len(items)} items wait: one machine is kept free for short jobs; this "
                           "batch's next piece starts when another of its pieces ends")
            else:
                message = (f"{len(queued)} of {len(items)} items wait for a render machine: this call holds "
                           f"{rec.units} and the other {self.max_workers - rec.units} of the engine's "
                           f"{self.max_workers} are in use or kept for higher priorities; each waiting item starts "
                           "as one frees")
        elif queued:
            return None   # a lone call between accept and mint: it starts at once
        else:
            code = "WORKER_STARTING"
            message = (f"{len(starting)} of this call's {len(items)} machines are starting; the longest has "
                       f"waited {int(now - since)} s")
        return {"code": code, "message": message, "items": len(items), "running": running,
                "waiting": len(queued), "starting": len(starting), "since": iso(since) if since is not None else None}

    def _waiting_in_line(self, rec: _Call, items: int) -> dict[str, Any]:
        """``waiting`` for a call in line (module docstring, Admission): how many jobs are ahead of it, in plain words."""
        ahead = self._ahead(rec)
        key = self._scope_key(rec)
        jobs = "1 job is" if ahead == 1 else f"{ahead} jobs are"
        if self._backing_off(rec):
            why = (f"{jobs} ahead of this one; the render machines are busy: there was no room for another one a moment "
                   f"ago, so this job asks again in {-int(self.clock() - rec.retry_at)} s and keeps its place in line")
        elif ahead == 0 and self._others_lined(key) and self._scope_units(key) >= self._share_cap(rec.call.priority):
            why = (f"this workspace already runs {self._scope_units(key)} of the {self.max_workers} render machines and "
                   "others are waiting, so it starts when one of its own jobs ends")
        elif (batch := self._kin_batch(rec)) is not None:
            why = (f"{jobs} ahead of this one; this workspace's own batch runs {batch.units} of the {self.max_workers} "
                   "render machines and gives one back as its next piece ends")
        else:
            why = (f"{jobs} ahead of this one; every one of the {self.max_workers} render machines is in use or kept "
                   "for higher priorities, and it starts as a machine frees")
        since = rec.line_since
        doc = {"code": "RENDER_MACHINES_BUSY", "message": why, "items": items, "running": 0, "waiting": items,
               "starting": 0, "ahead": ahead, "since": iso(since) if since is not None else None,
               **self._expected_doc(ahead, rec.call.priority)}
        if rec.call.deadline_s is not None and since is not None:
            doc["deadline_at"] = iso(since + rec.call.deadline_s)
        return doc

    # -- shared machines (module docstring, Machines) -----------------------------------------------------------

    @staticmethod
    def _env_int(name: str, default: int, minimum: int = 0) -> int:
        raw = os.environ.get(name)
        if raw is not None and raw.strip() != "":
            try:
                return max(minimum, int(raw.strip()))
            except ValueError:
                pass
        return max(minimum, default)

    @staticmethod
    def _env_float(name: str, default: float, minimum: float = 0.0) -> float:
        raw = os.environ.get(name)
        if raw is not None and raw.strip() != "":
            try:
                return max(minimum, float(raw.strip()))
            except ValueError:
                pass
        return max(minimum, default)

    def _cold_boot_tier(self, tier_name: str) -> bool:
        tier = self.tiers.get(tier_name)
        return bool(tier is not None and (getattr(tier, "lead_s", 0) or 0) > 0
                    and getattr(tier, "only_kind", None) is None)   # most of Azure's machines are sandboxes, up in seconds

    def _cold_boot(self, spec: OpSpec) -> bool:
        return self._cold_boot_tier(spec.tier)

    def _only_kind(self, spec: OpSpec) -> str | None:
        """The one kind every machine of the op's tier is (``AcaTier.only_kind``: an Azure sandbox is a ``cpu`` machine),
        or None where the kind is known only once a machine is placed."""
        return getattr(self.tiers.get(spec.tier), "only_kind", None)

    def _packs(self, spec: OpSpec) -> bool:
        """Whether the op's machines pack by weight (``CPU_SEAT_UNITS``, GPU memory): on Google's and on Azure's. The
        waits for a machine that is still starting are apart (``_cold_boot``): a sandbox is up in seconds."""
        return self._cold_boot(spec) or self._only_kind(spec) is not None

    def _made_as(self, spec: OpSpec) -> dict[str, Any]:
        """What a new machine's row knows of its kind: the tier's one kind, else every kind the op may be given."""
        kind = self._only_kind(spec)
        return {"machines": tuple(spec.machines) if kind is None else (kind,), "placed_kind": kind}

    def _cpu_gib(self, spec: OpSpec) -> int:
        """The memory of the CPU machine the op is packed on: the sandbox class's on Azure, else Google's CPU type's."""
        if self._only_kind(spec) == "cpu":
            return int(self.tiers[spec.tier].size(spec.cls)["gib"])
        return MACHINE_TYPES["cpu"].ram_gib

    def _target_kind(self, spec: OpSpec, call: RenderCall) -> str:
        only = self._only_kind(spec)
        if only is not None:
            return only
        machines = tuple(spec.machines)
        if machines == ("cpu",) or not any(m in GPU_MACHINES for m in machines):
            return "cpu"
        if call.max_gpu == "l4" or "g4" not in machines:
            return "l4" if "l4" in machines else machines[0]
        return "g4"

    def _gpu_pack_limit(self, kind: str) -> int:
        default = GPU_PACK_MAX.get(kind, 1)
        return self._env_int(f"RENDER_GPU_PACK_{kind.upper()}", default, minimum=1)

    def _wave_cap_for(self, spec: OpSpec, call: RenderCall) -> int | None:
        kind = self._target_kind(spec, call)
        env_key = f"RENDER_WAVE_CAP_{kind.upper()}"
        if env_key in os.environ:
            val = self._env_int(env_key, 0, minimum=0)
            return val if val > 0 else None
        if not self._cold_boot(spec):
            return None
        val = WAVE_CAP.get(kind, 0)
        return val if val > 0 else None

    def _handoff_wait_s(self, spec: OpSpec, call: RenderCall) -> float:
        kind = self._target_kind(spec, call)
        for env_key in (f"RENDER_HANDOFF_WAIT_{kind.upper()}_S", "RENDER_HANDOFF_WAIT_S"):
            if env_key in os.environ:
                return self._env_float(env_key, 0.0, minimum=0.0)
        if not self._cold_boot(spec):
            return 0.0
        return float(HANDOFF_WAIT_S.get(kind, 0.0))

    def _handoff_boot_wait_s(self, spec: OpSpec, call: RenderCall, base_wait_s: float) -> float:
        if base_wait_s <= 0:
            return 0.0
        kind = self._target_kind(spec, call)
        for env_key in (f"RENDER_HANDOFF_BOOT_WAIT_{kind.upper()}_S", "RENDER_HANDOFF_BOOT_WAIT_S"):
            if env_key in os.environ:
                return max(base_wait_s, self._env_float(env_key, base_wait_s, minimum=0.0))
        if f"RENDER_HANDOFF_WAIT_{kind.upper()}_S" in os.environ or "RENDER_HANDOFF_WAIT_S" in os.environ:
            return base_wait_s
        if not self._cold_boot(spec):
            return base_wait_s
        return max(base_wait_s, float(HANDOFF_BOOT_WAIT_S.get(kind, base_wait_s)))

    def _saturated_seat_wait_s(self, spec: OpSpec, call: RenderCall) -> float:
        """Grace wait (seconds) before cold-booting another VM when a compatible active warm VM is saturated
        (0 free seats) and the overflow backlog is small."""
        kind = self._target_kind(spec, call)
        for env_key in (f"RENDER_SATURATED_SEAT_WAIT_{kind.upper()}_S", "RENDER_SATURATED_SEAT_WAIT_S"):
            if env_key in os.environ:
                return self._env_float(env_key, 0.0, minimum=0.0)
        if not self._cold_boot(spec):
            return 0.0
        return float(SATURATED_SEAT_WAIT_S.get(kind, 0.0))

    def _warm_slot_capacity(self, warm: _Warm, spec: OpSpec, call: RenderCall) -> int:
        """Concurrent slot capacity of ``warm`` for ``(spec, call)``."""
        if gpu_bound(spec, call.params) or warm.rider_gpu_bound:
            return 1
        kind = warm.placed_kind or (warm.machines[0] if len(warm.machines) == 1 else self._target_kind(spec, call))
        if kind in GPU_MACHINES:
            mt = MACHINE_TYPES.get(kind)
            vram_slots = (max(1, int(max(0.0, mt.vram_gib - GPU_RESERVE_GIB) // gpu_seat_vram_gib(spec)))
                          if mt is not None and mt.vram_gib > 0 else 1)
            return max(1, min(self._gpu_pack_limit(kind), vram_slots))
        if kind == "cpu" and self._packs(spec):
            return effective_cpu_seats(spec, self._cpu_gib(spec), call.params)
        return 1 if takes_whole(spec, call.params) else max(1, warm.seats)

    def _batch_overflow_wait_s(
        self, rec: _Call, spec: OpSpec, machines: Sequence[_Warm], open_items: int
    ) -> float:
        """Remaining saturated warm-seat grace wait (seconds) for a shared batch, or 0.0 to allow scaling out now.

        When the batch already holds at least one active warm VM (``sandbox_id is not None``) and the overflow beyond
        its live warm capacity is small (``1 <= overflow <= warm_capacity``), hold off cold-booting an extra VM for up
        to ``_saturated_seat_wait_s`` so fast ops reuse the warm VM's next free seat. Large bursts
        (``overflow > warm_capacity``) return 0.0 immediately and scale out up to ``WAVE_CAP``.
        """
        grace_s = self._saturated_seat_wait_s(spec, rec.call)
        if grace_s <= 0:
            rec.overflow_since = None
            return 0.0
        up = [w for w in machines if w.sandbox_id is not None and not w.draining and not w.abandoned]
        if not up:
            rec.overflow_since = None
            return 0.0
        if any(w.sandbox_id is None and not w.draining and not w.abandoned for w in machines):
            return 0.0   # another VM is already starting for this batch
        warm_capacity = sum(self._warm_slot_capacity(w, spec, rec.call) for w in up)
        overflow = open_items - warm_capacity
        if overflow <= 0 or overflow > warm_capacity:
            rec.overflow_since = None
            return 0.0
        now = self.clock()
        if rec.overflow_since is None:
            rec.overflow_since = now
        remaining = (rec.overflow_since + grace_s) - now
        return remaining if remaining > 0 else 0.0

    def _idle_first_s(self, kind: str) -> float:
        default = float(GCE_IDLE_FIRST_S.get(kind, MACHINE_IDLE_S))
        return self._env_float(f"RENDER_IDLE_FIRST_{kind.upper()}_S", default, minimum=1.0)

    def _idle_tail_min_s(self, kind: str) -> float:
        default = float(GCE_IDLE_TAIL_MIN_S.get(kind, MACHINE_IDLE_S))
        return self._env_float(f"RENDER_IDLE_TAIL_MIN_{kind.upper()}_S", default, minimum=1.0)

    def _idle_tail_s(self, kind: str) -> float:
        default = float(GCE_IDLE_TAIL_S.get(kind, MACHINE_IDLE_S))
        return self._env_float(f"RENDER_IDLE_TAIL_{kind.upper()}_S", default, minimum=1.0)

    def _idle_excess_s(self) -> float:
        return self._env_float("RENDER_IDLE_EXCESS_S", GCE_IDLE_EXCESS_S, minimum=1.0)

    def _idle_ttl_for(self, warm: _Warm, kind: str) -> float:
        """Work-proportional asymmetric idle hold for a cold-boot machine.

        First-shot VMs hold briefly (``GCE_IDLE_FIRST_S``). Proven multi-call wave survivors (``warm.calls >= 2``)
        scale between ``GCE_IDLE_TAIL_MIN_S`` and ``GCE_IDLE_TAIL_S`` in proportion to measured ``warm.active_op_s``
        so short bursts never linger idle on expensive G4/CPU VMs while heavy waves bridge multi-step gaps.
        """
        if warm.calls < 2:
            return self._idle_first_s(kind)
        cap = self._idle_tail_s(kind)
        floor = min(cap, self._idle_tail_min_s(kind))
        ratio = float(GCE_IDLE_WORK_RATIO.get(kind, 0.75))
        return round(min(cap, max(floor, warm.active_op_s * ratio)), 3)

    def _schedule_expire(self, warm: _Warm, since: float) -> None:
        """Schedule (or tighten) the single idle-expiry sleeper for ``warm``."""
        warm.cancel_expire()
        warm.expire_task = self._spawn_free(self._expire_idle(warm, since))

    def _batch_has_gpu_bound(self, rec: _Call, spec: OpSpec) -> bool:
        if gpu_bound(spec, rec.call.params):
            return True
        if rec.children:
            return any(gpu_bound(spec, self._calls[c].call.params) for c in rec.children if c in self._calls)
        return any(gpu_bound(spec, rec.call.item_params(i)) for i in range(len(rec.call.items)))

    def _expected_batch_slots(self, spec: OpSpec, call: RenderCall) -> int:
        if takes_whole(spec, call.params) or any(takes_whole(spec, call.item_params(i)) for i in range(len(call.items))):
            return 1
        if not self._packs(spec):
            return max(1, spec.seats)
        if gpu_bound(spec, call.params) or any(gpu_bound(spec, call.item_params(i)) for i in range(len(call.items))):
            return 1
        kind = self._target_kind(spec, call)
        if kind == "cpu":
            return effective_cpu_seats(spec, self._cpu_gib(spec))
        mt = MACHINE_TYPES.get(kind)
        vram_slots = (max(1, int(max(0.0, mt.vram_gib - GPU_RESERVE_GIB) // gpu_seat_vram_gib(spec)))
                      if mt is not None and mt.vram_gib > 0 else 1)
        return max(1, min(self._gpu_pack_limit(kind), vram_slots))

    def _batch_machines_needed(self, spec: OpSpec, call: RenderCall, items: int) -> int:
        slots = self._expected_batch_slots(spec, call)
        needed = -(-items // max(1, slots))
        cap = self._wave_cap_for(spec, call)
        return min(needed, cap) if cap is not None else needed

    def _add_rider(self, warm: _Warm, rec: _Call, spec: OpSpec) -> None:
        warm.riders.add(rec.call_id)
        warm.rider_ops[rec.call_id] = spec.name
        warm.rider_units[rec.call_id] = cpu_seat_units(spec, self._cpu_gib(spec), rec.call.params)
        warm.rider_vram[rec.call_id] = gpu_seat_vram_gib(spec)
        if gpu_bound(spec, rec.call.params):
            warm.rider_gpu_bound.add(rec.call_id)

    @staticmethod
    def _remove_rider(warm: _Warm, call_id: str) -> None:
        warm.riders.discard(call_id)
        warm.rider_ops.pop(call_id, None)
        warm.rider_units.pop(call_id, None)
        warm.rider_vram.pop(call_id, None)
        warm.rider_gpu_bound.discard(call_id)

    @staticmethod
    def _clear_riders(warm: _Warm) -> None:
        warm.riders.clear()
        warm.rider_ops.clear()
        warm.rider_units.clear()
        warm.rider_vram.clear()
        warm.rider_gpu_bound.clear()

    @staticmethod
    def _note_placed(warm: _Warm, handle: TierHandle) -> None:
        """Record actual placed machine kind from ``handle.data`` and narrow ``warm.machines`` to that confirmed kind."""
        data = handle.data or {}
        placed = data.get("placed") if isinstance(data.get("placed"), Mapping) else {}
        kind = _placed_kind_of(data)
        if kind is not None:
            warm.placed_kind = kind
            warm.machines = (kind,)
        prov = placed.get("provisioning") or data.get("provisioning")
        if prov:
            warm.provisioning = str(prov)

    def _kind_compatible(self, warm: _Warm, call: RenderCall, spec: OpSpec, *, allow_cpu_fallback: bool = False) -> bool:
        """Guard GPU-bound ops (EEVEE) onto confirmed GPU VMs and keep GPU-preferring ops off unrelated CPU boxes, except
        where every machine is one (Azure): waiting for a GPU there would never end."""
        allow_cpu_fallback = allow_cpu_fallback or self._only_kind(spec) == "cpu"
        if gpu_bound(spec, call.params):
            return warm.placed_kind in GPU_MACHINES
        if not allow_cpu_fallback and spec.machines and spec.machines[0] in GPU_MACHINES and warm.placed_kind == "cpu":
            return False
        return True

    def _machine_has_room(
        self, warm: _Warm, call: RenderCall, spec: OpSpec, *, cross_op: bool = True, allow_cpu_fallback: bool = False
    ) -> bool:
        """Whether ``warm`` can host ``call`` alongside its current riders under weighted CPU / GPU MPS limits."""
        if not (warm.runs(spec)
                and self._kind_compatible(warm, call, spec, allow_cpu_fallback=allow_cpu_fallback)
                and warm.matches_policy(call)):
            return False
        if gpu_bound(spec, call.params) or warm.rider_gpu_bound:
            return len(warm.riders) == 0
        if warm.placed_kind in GPU_MACHINES:
            limit = self._gpu_pack_limit(warm.placed_kind)
            if len(warm.riders) >= limit:
                return False
            if not warm.riders:
                return True
            mt = MACHINE_TYPES.get(warm.placed_kind)
            budget = max(0.0, mt.vram_gib - GPU_RESERVE_GIB) if mt is not None else 0.0
            return sum(warm.rider_vram.values()) + gpu_seat_vram_gib(spec) <= budget
        if warm.placed_kind == "cpu" or (self._cold_boot(spec) and warm.machines == ("cpu",)):
            if not warm.riders:
                return True
            return sum(warm.rider_units.values()) + cpu_seat_units(spec, self._cpu_gib(spec), call.params) <= CPU_SEAT_UNITS
        if warm.riders and (takes_whole(spec, call.params) or any(
                takes_whole(self.ops[self._calls[r].call.op], self._calls[r].call.params) for r in warm.riders if r in self._calls)):
            return False
        if len(warm.riders) >= warm.seats:
            return False
        if not cross_op:
            if warm.seats != spec.seats:
                return False
            return all(r in self._calls and self._calls[r].call.op == call.op for r in warm.riders)
        return True

    def _multi_slot_capable(self, rec: _Call, spec: OpSpec, warm: _Warm | None = None) -> bool:
        """Whether ``rec``'s machine may run concurrent riders (so ``alone``/``ALONE_CLEAR`` must stay off)."""
        if spec.seats > 1:
            return True
        if gpu_bound(spec, rec.call.params):
            return False
        if warm is not None and warm.placed_kind in GPU_MACHINES:
            return self._gpu_pack_limit(warm.placed_kind) > 1
        if warm is not None and warm.placed_kind == "cpu":
            return effective_cpu_seats(spec, self._cpu_gib(spec)) > 1
        if self._packs(spec):
            kind = self._target_kind(spec, rec.call)
            if kind == "cpu":
                return effective_cpu_seats(spec, self._cpu_gib(spec)) > 1
            return self._gpu_pack_limit(kind) > 1
        return False

    def _uses_lazy_maker(self, rec: _Call, spec: OpSpec) -> bool:
        """Whether a shared batch allocates lazy-maker machines (booted by the first seated child via ``tier.submit``)
        instead of ``tier.prepare``. On Azure (``only_kind``) a one-seat row's batch is prepared too: an item tied to the
        machine it boots waited for it while another machine of its batch stood empty (22 Dec 2026: one sandbox drew 19
        of 24 pages in 30 s, and the batch then waited 43 s for five VMs with one page each)."""
        return not ((shares(spec, rec.call.hold_s) or self._only_kind(spec) is not None) and rec.call.provisioning != "spot" and rec.call.max_gpu is None
                    and rec.call.priority != TRAINING and not self._batch_has_gpu_bound(rec, spec))

    def _shares(self, rec: _Call) -> bool:
        """Whether the call runs on shared/reusable machines: plain calls and reusable batches (including 1-seat GPU
        and CPU batches), excluding sessions, warm states, joined split captures, and non-cold-boot EEVEE calls."""
        if rec.side or rec.call.session_id or self._on_states(rec):
            return False
        spec = self.ops[rec.call.op]
        top = self._calls.get(rec.parent) if rec.parent is not None else rec
        if top is not None and top.call.items and joined(spec, top.call.items):
            return False
        if gpu_bound(spec, rec.call.params) or (top is not None and self._batch_has_gpu_bound(top, spec)):
            return self._cold_boot(spec) and reuses(spec, rec.call.hold_s)
        return reuses(spec, rec.call.hold_s)

    def _reused(self, rec: _Call, worker: Any, *, warm: _Warm | None = None) -> Any:
        """A reusable call's worker: ``shared=True, one_use=False, auto_delete_s=SHARED_DELETE_S``. Exclusive 1-seat
        calls keep ``alone=True``; multi-slot CPU and GPU MPS VMs set ``alone=False`` so concurrent riders never wipe
        one another's workspace."""
        if worker.shared or not self._shares(rec):
            return worker
        alone = not self._multi_slot_capable(rec, self.ops[rec.call.op], warm)
        return dc_replace(worker, shared=True, alone=alone, one_use=False, auto_delete_s=SHARED_DELETE_S)

    @staticmethod
    def _keeps_states(spec: OpSpec, call: RenderCall) -> bool:
        """Whether a call with items runs them on warm states (module docstring, Warm states): a warm row on ACA, no
        session, no hold, ``keep_warm_s`` over 0, not a split capture, and a session family that hosts the op."""
        if not (spec.warm is not None and spec.tier == "aca" and bool(call.items) and not call.session_id
                and not call.hold_s and call.keep_warm_s > 0 and not joined(spec, call.items)):
            return False
        family = next((row for row in SESSION_FAMILIES.values()
                       if row["kind"] != "world" and row["ops"].get("cpu") == spec.name), None)
        if family is None:
            return False
        if family["kind"] == "scene":   # as ``_state_place``: the first .blend listed is the one rendered
            blends = [i.name for i in call.inputs if i.name.endswith(".blend")]
            return bool(blends) and blends[0] == call.params.get("blend")
        return True

    def _on_states(self, rec: _Call) -> bool:
        """Whether this call, or the call this item belongs to, runs its items on warm states."""
        top = self._calls.get(rec.parent) if rec.parent is not None else rec
        return top is not None and self._keeps_states(self.ops[top.call.op], top.call)

    def _caller_scope(self, call: RenderCall) -> str | None:
        """The scope whose staging a call may name and under which its outputs are kept (``protocol.own_staging``,
        ``output_blob``): a session call's session's ``scope`` (a session call names none of its own), else the
        call's."""
        sess = self._sessions.get(call.session_id) if call.session_id else None
        return sess.request.scope if sess is not None else call.scope

    @staticmethod
    def _scope(call: RenderCall) -> str | None:
        """The isolation line of warm states and idle machines: the call's ``scope``, its ``tag`` when it names none."""
        return call.scope or call.tag

    def _call_machines(self, rec: _Call) -> list[_Warm]:
        """The machines the call holds: up, or asked for and not given up."""
        return [w for w in self._warm.values() if w.shared and w.busy == rec.call_id]

    def _waiting_items(self, rec: _Call) -> list[_Call]:
        """The call's open items on no machine or side-pool container yet."""
        return [c for c in (self._calls[i] for i in rec.children)
                if not c.result.terminal and c.machine is None and c.handle is None and not c.side]

    def _waiting_for_seats(self, rec: _Call, items: list[_Call]) -> dict[str, Any] | None:
        """``waiting`` for a shared call: its items not yet on a machine, or seated on machines still starting."""
        open_items = [c for c in items if not c.result.terminal]
        waiting = [c for c in open_items if c.machine is None and c.handle is None and not c.side]
        if not waiting:
            starting_items = [c for c in open_items if c.handle is None and c.dispatched_at is not None]
            if not starting_items:
                return None
            now = self.clock()
            since = min(c.dispatched_at for c in starting_items if c.dispatched_at is not None)
            running = sum(1 for c in open_items if c.handle is not None)
            return {"code": "WORKER_STARTING",
                    "message": (f"{len(starting_items)} of this call's {len(items)} machines are starting; "
                                f"the longest has waited {int(now - since)} s"),
                    "items": len(items), "running": running, "waiting": 0,
                    "starting": len(starting_items), "since": iso(since)}
        machines = self._call_machines(rec)
        up = [w for w in machines if w.sandbox_id is not None]
        starting = [w for w in machines if w.sandbox_id is None]
        seats = self._expected_batch_slots(self.ops[rec.call.op], rec.call)
        running = len(open_items) - len(waiting)
        now, since = self.clock(), min((w.asked_at for w in starting if w.asked_at is not None), default=None)
        if starting:
            code = "WORKER_STARTING"
            message = (f"{len(waiting)} of {len(items)} items wait for a machine: {len(up)} of this call's machines run "
                       f"{running} items (up to {seats} each) and {len(starting)} more are still starting; the longest "
                       f"has waited {int(now - since) if since is not None else 0} s")
        else:
            code = "RENDER_MACHINES_BUSY"
            message = (f"{len(waiting)} of {len(items)} items wait for a seat: every seat of this call's {len(up)} "
                       f"machines is taken (up to {seats} items each); each waiting item starts as one ends")
            if self._express_waits(rec):
                message += "; one machine is kept free for short jobs, so this batch's next piece starts when another of its pieces ends"
        return {"code": code, "message": message, "items": len(items), "running": running, "waiting": len(waiting),
                "starting": len(starting), "since": iso(since) if since is not None else None}

    def _assign_side_items(self, rec: _Call, spec: OpSpec) -> None:
        """Assign unplaced CPU-batch children that fit the side pool synchronously before asking Azure VMs."""
        side = self.side
        if side is None or not side.machines or rec.call.session_id or joined(spec, rec.call.items):
            return
        tenant = self._tenant(rec.tenant)
        for child_id in rec.children:
            child = self._calls[child_id]
            if (child.result.terminal or child.handle is not None or child.machine is not None or child.side
                    or any(row.get("side") for row in child.result.attempts)):
                continue
            if side.resting() or self._side_running() >= side.machines:
                break
            if not self._side_room(tenant, spec, child.call):
                continue
            child.side = True
            self._record(child)

    async def _run_shared_items(self, rec: _Call) -> None:
        """A shared op's items on the call's machines (module docstring, Machines), then the call settles from them.
        Every machine the call needs is asked for here, at once, before any item waits; however the items end, every
        machine the call still holds leaves it. Items that fit the side pool start there without asking Azure VMs."""
        if rec.result.state == "queued":
            rec.result = _replace(rec.result, state="running", started_at=iso(self.clock()))
            self._record(rec)
        await self._precheck_batch_consent(rec, self.ops[rec.call.op])
        spec = self.ops[rec.call.op]
        if not rec.cancel_requested:
            if not rec.call.session_id and not self._on_states(rec):
                self._assign_side_items(rec, spec)
                if not self._waiting_items(rec):
                    self._units_to_machines(rec)
                else:
                    self._ask_machines(rec, spec)
            else:
                self._ask_machines(rec, spec)
        fenced = False
        tasks = [asyncio.create_task(self._shared_item(rec, child_id, spec)) for child_id in rec.children]
        try:
            await asyncio.gather(*tasks)
        except LedgerFenced:
            fenced = True
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise
        finally:
            if not fenced:
                for warm in self._call_machines(rec):
                    self._release_machine(warm)
        await self._finish_items(rec)

    async def _shared_item(self, rec: _Call, child_id: str, spec: OpSpec) -> None:
        """One item: a seat on a machine of its call (or its side-pool container), then its run. An item a restart found
        already placed (its handle, its side flag, or the machine its ledger row names) runs on there, so its start is
        never sent to a second machine."""
        child = self._calls[child_id]
        if child.result.terminal:
            return
        placed = child.handle is not None or child.machine is not None or child.side
        if not placed and not rec.call.session_id and not self._on_states(rec):
            if self._side_room(self._tenant(rec.tenant), spec, child.call):
                child.side = True
                self._record(child)
                placed = True
        if not placed:
            placed = await self._seat(rec, child, spec) is not None
        fenced = False
        try:
            if rec.cancel_requested and not child.result.terminal:
                await self._settle(child, "cancelled", None)
                return
            if not placed:
                await self._settle(child, "failed", dict(rec.create_error or {
                    "code": "WORKER_CREATE_FAILED", "message": "no machine could be made for this call"}))
                return
            resumed = child.result.state == "running"
            await self._run(child, resumed=resumed, past_wall=resumed and child.wall_deadline is not None
                            and self.clock() >= child.wall_deadline + WALL_GRACE_S)
        except (LedgerFenced, asyncio.CancelledError):
            fenced = True
            raise
        finally:
            if not fenced:
                held = self._warm.get(child.machine) if child.machine else None
                if held is not None:
                    self._remove_rider(held, child_id)
                    if held.maker == child_id and held.sandbox_id is None:
                        held.maker = None
                self._share_machines(rec)
                self._tidy_machines(rec)
                self._room_changed()

    def _share_machines(self, rec: _Call) -> None:
        """Fair share for a shared call (module docstring, Admission): while it yields (``_yields``: its tenant and scope
        hold more than their share and another waits in line, or a call of its own scope waits holding no unit), the
        first of its machines with no item left on it leaves the call, giving its unit back (``_units_to_machines``).
        While every machine has items, one takes no new item, so a machine of several seats empties too; that choice
        holds no other machine back, since nobody knows which piece ends first (20 Dec 2026: the one chosen was on a
        43-minute piece, and a job of one minute waited for it while 18 pieces ended on the other machines). Once the
        call no longer yields, nothing drains."""
        machines = [w for w in self._call_machines(rec) if w.sandbox_id is not None]
        yields = self._yields(rec)
        empty = next((w for w in machines if not w.riders and (w.draining or len(machines) > 1)), None) if yields else None
        if not yields or empty is not None:
            for warm in machines:
                warm.draining = False
        if empty is not None:
            empty.abandoned = True   # not kept idle for this call: its unit, and itself where it fits, go to the line
            self._release_machine(empty)
        elif yields and len(machines) > 1 and not any(w.draining for w in machines):
            min(machines, key=lambda w: (len(w.riders), -(w.asked_at or 0.0))).draining = True

    async def _seat(self, rec: _Call, child: _Call, spec: OpSpec) -> _Warm | None:
        """A seat for the item: the least loaded machine of its call that is up and has a free seat, waiting for one
        (a machine coming up or an item ending) while machines are asked for. None when the call is cancelled or no
        machine can come (its creates failed)."""
        async with self._room:
            while True:
                if rec.cancel_requested:
                    return None
                self._share_machines(rec)   # over its share, a machine drains before this item could take its seat
                machine = self._free_seat(rec, child, spec)
                if machine is not None:
                    if machine.sandbox_id is None and machine.creating is None and machine.maker is None:
                        machine.maker = child.call_id
                    self._add_rider(machine, child, spec)
                    child.machine = machine.name
                    if machine.sandbox_id is not None:
                        child.result = _replace(child.result, worker={**child.result.worker, "reused": True})
                        rec.overflow_since = None   # warm seat made progress: reset saturated overflow grace timer
                    rec.full_since = None   # seated: a later loss of every machine counts its line time afresh
                    self._tidy_machines(rec)   # the last waiting item seated: creates still refused are given up
                    return machine
                if (rec.full_since is not None and not self._call_machines(rec)
                        and self.clock() - rec.full_since >= LINE_MAX_S):
                    rec.create_error = self._line_expired()
                    return None
                if not self._ask_machines(rec, spec):
                    return None
                if self._free_seat(rec, child, spec) is not None:
                    continue
                if self._backing_off(rec):   # Azure refused its machine: asked again once its wait is out
                    try:
                        await asyncio.wait_for(self._room.wait(), LINE_CHECK_S)
                    except asyncio.TimeoutError:
                        pass
                    continue
                open_items = sum(1 for c in rec.children if not self._calls[c].result.terminal and not self._calls[c].side)
                grace_rem = self._batch_overflow_wait_s(rec, spec, self._call_machines(rec), open_items)
                if grace_rem > 0:
                    try:
                        await asyncio.wait_for(self._room.wait(), grace_rem)
                    except asyncio.TimeoutError:
                        pass
                    continue
                await self._room.wait()

    def _free_seat(self, rec: _Call, child: _Call | None = None, spec: OpSpec | None = None) -> _Warm | None:
        spec = spec or self.ops[rec.call.op]
        call = child.call if child is not None else rec.call
        machines = self._call_machines(rec)
        up = [w for w in machines
              if w.sandbox_id is not None and not w.draining
              and self._machine_has_room(w, call, spec, allow_cpu_fallback=True)]
        if up:
            return min(up, key=lambda w: (len(w.riders), w.asked_at or 0.0))
        if self._backing_off(rec):
            return None
        lazy = [w for w in machines
                if w.sandbox_id is None and w.creating is None and w.maker is None and not w.draining and not w.abandoned]
        return min(lazy, key=lambda w: w.asked_at or 0.0) if lazy else None

    @staticmethod
    def _machines_needed(spec: OpSpec, items: int) -> int:
        """The machines a shared call's ``items`` fit on at the op's ``seats``: ceil(items / seats)."""
        return -(-items // max(1, spec.seats))

    def _ask_machines(self, rec: _Call, spec: OpSpec) -> bool:
        """Machines for the call's waiting items, all asked for at once: ceil(open items / seats), never more than its
        units (each further unit from the line as one frees, ``_serve_line``: the call stands there while it holds as
        many machines as units), an idle machine of its tenant and scope first, else a new one asked for in the
        background. True while a machine of the call is up or starting, or one may still come (its creates have not
        all failed): its items then wait for a seat."""
        machines = self._call_machines(rec)
        while self._waiting_items(rec):
            open_items = sum(1 for c in rec.children if not self._calls[c].result.terminal and not self._calls[c].side)
            needed = self._batch_machines_needed(spec, rec.call, open_items)
            while len(machines) < min(rec.units, needed) and rec.create_failures < MACHINE_CREATE_TRIES:
                machine = self._take_idle_machine(rec, spec, owner=rec.call_id)
                if machine is None:
                    if self._backing_off(rec):   # an idle machine needs no create; a new one waits out Azure's refusal
                        break
                    if self._batch_overflow_wait_s(rec, spec, machines, open_items) > 0:
                        break   # brief saturated warm-seat grace wait before cold-booting another VM for small overflow
                    machine = self._ask_machine(rec, spec)
                    rec.overflow_since = None
                machines.append(machine)
            held = rec.units
            self._serve_line()
            if rec.units == held:
                break
            machines = self._call_machines(rec)   # the grant may have claimed an idle machine (``_claim_idle``)
        return bool(machines) or rec.create_failures < MACHINE_CREATE_TRIES

    def _refused_idle_fallback(self, rec: _Call | None) -> bool:
        """True when a refused/failed create or active refusal window should let calls fall back to idle sandboxes."""
        now = self.clock()
        if self._full_at is not None and now - self._full_at < AZURE_FULL_FRESH_S:
            return True
        if self._refused_at is not None and now - self._refused_at < REFUSED_RECENT_S:
            return True
        parent = self._calls.get(rec.parent) if rec is not None and rec.parent is not None else None
        for target in (rec, parent):
            if target is not None and (target.full_tries > 0 or target.full_since is not None or target.create_failures > 0):
                return True
        return False

    def _prefers_vm_over_idle(
        self,
        warm: _Warm,
        tenant: str,
        call: RenderCall,
        spec: OpSpec,
        *,
        rec: _Call | None = None,
        prefer_vm: bool = True,
    ) -> bool:
        """True when a heavy eligible call should bypass an idle sandbox so the tier's VM router places it on a big VM.
        Explicitly keeps films, interactive sessions, warm/held sandboxes, and non-walled/unproved ops on sandboxes."""
        if not prefer_vm or self._refused_idle_fallback(rec):
            return False
        router = getattr(self.tiers.get(spec.tier), "_group", None)
        ask = getattr(router, "prefers_vm_over_idle", None)
        if not callable(ask) or call.hold_s or call.session_id:
            return False
        tenant_obj = self.tenants.get(tenant)
        if tenant_obj is None:
            return False
        scope = self._scope(call)
        if rec is None:
            from types import SimpleNamespace  # noqa: PLC0415

            probe = SimpleNamespace(call=call, tenant=tenant, scope=scope, parent=None, scene_work=None)
        else:
            probe = rec
        labels: dict[str, Any] = {
            "op": call.op,
            "sandbox": warm.name,
            "scope": scope or "",
            **self._work_label(probe, spec),
            **(self._berth_labels(rec, spec) if rec is not None else {}),
        }
        if call.priority == TRAINING or call.provisioning == "spot":
            labels["provisioning"] = "spot"
        work_s = float(labels.get("work_s") or 0)
        return bool(ask(
            op=call.op,
            image_id=warm.image_id,
            hosts=self._hosts(tenant_obj, spec),
            labels=labels,
            work_s=work_s,
            tenant=tenant,
            sandbox_id=str(warm.sandbox_id or ""),
        ))

    def _fits_idle(
        self,
        warm: _Warm,
        tenant: str,
        call: RenderCall,
        spec: OpSpec,
        *,
        rec: _Call | None = None,
        prefer_vm: bool = True,
    ) -> bool:
        """The one rule by which an idle machine may serve a call (``_idle_machine``)."""
        return (warm.shared and warm.busy is None and warm.sandbox_id is not None and not warm.abandoned
                and warm.tenant == tenant and warm.tag == self._scope(call) and warm.image_id == self._image(call, spec)
                and warm.cls == spec.cls and warm.idle_since is not None and self.clock() - warm.idle_since <= warm.ttl
                and warm.runs(spec) and self._kind_compatible(warm, call, spec) and warm.matches_policy(call)
                and not self._prefers_vm_over_idle(warm, tenant, call, spec, rec=rec, prefer_vm=prefer_vm))

    def _idle_machine(
        self,
        tenant: str,
        call: RenderCall,
        spec: OpSpec,
        *,
        rec: _Call | None = None,
        prefer_vm: bool = True,
    ) -> _Warm | None:
        """An up, idle machine of the call's tenant, scope, image and class inside its idle hold, any op whose machine
        kinds cover every kind it could be (``_Warm.machines``), or None. Prefers ``spec.machines`` priority order
        (e.g. ``g4`` before ``l4``) and the freshest tail survivor.
        Claiming nothing: ``_take_idle_machine`` and ``submit``'s idle-first both match through this one rule."""
        matches = [
            warm for warm in self._warm.values()
            if self._fits_idle(warm, tenant, call, spec, rec=rec, prefer_vm=prefer_vm)
        ]
        if not matches:
            return None
        order = {k: i for i, k in enumerate(spec.machines)}

        def rank(w: _Warm) -> tuple[int, float]:
            kind = w.placed_kind or (w.machines[0] if len(w.machines) == 1 else "")
            return (order.get(kind, len(order)), -(w.idle_since or 0.0))

        return min(matches, key=rank)

    def _take_idle_machine(self, rec: _Call, spec: OpSpec, *, owner: str, prefer_vm: bool = True) -> _Warm | None:
        """An idle machine of the call's tenant, scope, image and class inside its idle hold, now held by ``owner``."""
        warm = self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=prefer_vm)
        if warm is not None:
            warm.end_idle(self.clock())
            warm.idle_ttl_s = None
            warm.busy, warm.seats = owner, spec.seats   # it now serves this op: its seats, not the last op's
        return warm

    def _busy_seat(self, tenant: str, call: RenderCall, spec: OpSpec) -> _Warm | None:
        """A free seat for a plain call on a machine already running plain calls of the same tenant, scope, image and
        class (the least loaded, then the oldest), or None. On confirmed GCE CPU/GPU VMs, allows cross-op weighted CPU
        packing and GPU MPS packing bounded by ``CPU_SEAT_UNITS`` and VRAM; on unplaced/non-cold-boot boxes preserves
        per-op ``seats`` packing."""
        scope, image, found = self._scope(call), self._image(call, spec), []
        cold_boot = self._cold_boot(spec)
        for warm in self._warm.values():
            owner = self._calls.get(warm.busy) if warm.busy else None
            if not (warm.shared and owner is not None and owner.parent is None and not owner.children
                    and not owner.result.terminal and not warm.abandoned and not warm.draining
                    and warm.tenant == tenant and warm.tag == scope and warm.image_id == image and warm.cls == spec.cls):
                continue
            if cold_boot and warm.sandbox_id is None and warm.machines != ("cpu",):
                continue   # GPU-capable cold boot: wait in handoff until placed kind (g4/l4/cpu) is confirmed
            cross_op = warm.placed_kind is not None or (cold_boot and warm.machines == ("cpu",))
            if warm.runs(spec) and self._machine_has_room(warm, call, spec, cross_op=cross_op):
                found.append(warm)
        return min(found, key=lambda w: (len(w.riders), w.asked_at or 0.0)) if found else None

    def _take_unit(self, rec: _Call, spec: OpSpec) -> None:
        """A plain call that holds no unit (it was seated on another call's machine, ``_busy_seat``) takes one. None
        free is ``NoUnitFree``: the call was accepted, so it waits in line for one (``_stand_in_line``)."""
        try:
            rec.units = self._grant(self._tenant(rec.tenant), spec, rec.call.priority, 1, record=False)
        except CapacityRefusal as refusal:
            raise NoUnitFree(refusal.code, refusal.message, refusal.http) from None
        self._hold(rec.call_id, rec.call.priority, rec.tenant, rec.units, rec.gpu)
        self.ledger.append({**self._call_row(rec), "units": rec.units})

    def _leave_machine(self, rec: _Call, warm: _Warm) -> None:
        """A plain call leaves its shared machine. The last call to leave releases it (``_release_machine``); while
        other plain calls still run on it, the leaving call's hold passes to one of them, which takes the machine's unit
        when it holds none, so the machine is counted once in ``C`` and never goes idle under a running call."""
        self._remove_rider(warm, rec.call_id)
        if warm.busy != rec.call_id:
            return
        if not warm.riders:
            self._release_machine(warm)
            return
        if warm.sandbox_id is None:
            # it never came up (its maker's start failed or was cancelled): nothing is inherited, and each call seated
            # on it takes a unit and a machine of its own (``_pick_worker``)
            for rider in warm.riders:
                self._calls[rider].machine = None
            warm.busy = None
            self._clear_riders(warm)
            del self._warm[warm.name]
            self._room_changed()
            return
        heir = self._calls[min(warm.riders)]
        warm.busy = heir.call_id
        if rec.units and not heir.units:
            heir.units = rec.units   # the leaving call frees its own at its settle, in the same synchronous step
            self._hold(heir.call_id, heir.call.priority, heir.tenant, heir.units, heir.gpu)
            self.ledger.append({**self._call_row(heir), "units": heir.units})

    def _machine(self, rec: _Call, spec: OpSpec, name: str, *, owner: str) -> _Warm:
        warm = _Warm(name=name, tenant=rec.tenant, image_id=self._image(rec.call, spec), cls=spec.cls, sandbox_id=None,
                     handle={}, tier=spec.tier, busy=owner, tag=self._scope(rec.call), shared=True, seats=spec.seats,
                     asked_at=self.clock(), **self._made_as(spec))
        self._warm[name] = warm
        self._trim_for_create()
        return warm

    def _ask_machine(self, rec: _Call, spec: OpSpec) -> _Warm:
        """A new machine for the call: ``tier.prepare`` (its items take whichever machine is up first), or a lazy-maker ``_Warm``
        booted by its first seated child through ``tier.submit`` (preserving policy labels and 1-seat/GPU reuse)."""
        rec.machines_made += 1
        warm = self._machine(rec, spec, f"{spec.worker_name(rec.call_id)}-m{rec.machines_made}", owner=rec.call_id)
        if self._uses_lazy_maker(rec, spec):
            if rec.call.priority == TRAINING or rec.call.provisioning == "spot":
                warm.provisioning = "spot"
            if rec.call.max_gpu is not None:
                warm.max_gpu = rec.call.max_gpu
            return warm
        warm.creating = asyncio.get_running_loop().create_task(self._make_machine(rec, warm, spec))
        self._tasks.add(warm.creating)
        warm.creating.add_done_callback(self._tasks.discard)
        return warm

    async def _make_machine(self, rec: _Call, warm: _Warm, spec: OpSpec) -> None:
        """The machine's create, given up at Azure's next refusal once its call no longer wants it. A machine that
        arrives with no item of its call waiting leaves the call at once (``_release_machine``)."""
        try:
            tenant = self._tenant(rec.tenant)
            await self._trimmed()
            item = self._calls[rec.children[0]]
            asked = {**({} if shares(spec, rec.call.hold_s) else self._work_label(item, spec)), **self._berth_labels(item, spec)}
            own = {**({} if shares(spec, rec.call.hold_s) else {"shared": True}), **({"labels": asked} if asked else {})}
            handle = await self.tiers[spec.tier].prepare(spec, warm.name, tenant=tenant.name, tag=warm.tag,
                                                         image_id=warm.image_id, hosts=self._hosts(tenant, spec),
                                                         stop=lambda: warm.abandoned, **own)
        except Exception as error:  # noqa: BLE001 - the call's waiting items ask again or fail with this error
            if self._warm.get(warm.name) is warm:
                del self._warm[warm.name]
            if isinstance(error, CreateRefused):
                if not warm.abandoned:   # no failure of the call's: it asks again after its wait (``_seat``)
                    self._azure_full(rec, error)
            elif not warm.abandoned:
                rec.create_failures += 1
                rec.create_error = (self._failure(error) if isinstance(error, RenderRefusal) else
                                    {"code": "WORKER_CREATE_FAILED", "message": f"{type(error).__name__}: {str(error)[:200]}"})
            self._room_changed()
            return
        warm.sandbox_id, warm.handle = handle.ref, handle.to_json()
        self._note_placed(warm, handle)
        rec.full_tries, rec.full_since = 0, None
        self.ledger.append({"kind": "worker", **handle.worker_record()})
        if warm.busy != rec.call_id or not self._waiting_items(rec):
            self._release_machine(warm)
        self._room_changed()

    def _tidy_machines(self, rec: _Call) -> None:
        """With no item of the call waiting, creates still in flight are given up and machines running nothing leave
        the call (``_release_machine``). Lazy-maker machines actively booting for a seated child stay owned."""
        if self._waiting_items(rec):
            return
        for warm in self._call_machines(rec):
            if (warm.sandbox_id is None and warm.maker is None) or not warm.riders:
                self._release_machine(warm)
        self._units_to_machines(rec)

    def _release_machine(self, warm: _Warm) -> None:
        """The machine leaves its call: a part of a shared big VM (``tiers/berths.py``) is given back at once, since the next job
        gets one of its own size; any other is kept idle for its tenant and scope's next shared call, or deleted at once when
        Azure refused a create within ``REFUSED_RECENT_S`` or its call gave it up (``abandoned``), unless another call
        in line can run on it (``_line_wants``: that call takes it with its unit, ``_claim_idle``). On cold-boot tiers,
        the newest surviving tail VM gets ``GCE_IDLE_TAIL_S`` while excess burst VMs drain in ``GCE_IDLE_EXCESS_S``,
        always returning to 0 VMs at rest. A machine on Azure (``only_kind``) is held ``MACHINE_IDLE_S``."""
        if self._warm.get(warm.name) is not warm:
            return
        owner = self._calls.get(warm.busy) if warm.busy else None
        warm.busy, warm.maker, warm.draining = None, None, False
        self._clear_riders(warm)
        if owner is not None and owner.children and not owner.result.terminal:
            self._units_to_machines(owner)
        if warm.sandbox_id is None:
            warm.abandoned = True
            if warm.creating is None or warm.creating.done():
                del self._warm[warm.name]
            return
        now = self.clock()
        warm.idle_since, warm.idle_ttl_s = now, None
        unwanted = warm.abandoned or (self._refused_at is not None and now - self._refused_at < REFUSED_RECENT_S)
        warm.abandoned = False
        if is_berth(str(warm.sandbox_id)) or unwanted and not self._line_wants(warm, but=owner):
            warm.abandoned = True
            self._spawn_free(self._drop_warm(warm))
            return
        if warm.placed_kind is not None or self._cold_boot_tier(warm.tier):
            tail_kind = warm.placed_kind or (warm.machines[0] if len(warm.machines) == 1 else "cpu")
            # an Azure machine is back in seconds, so Google's holds, which make up for a minute's boot, are not for it
            azure = getattr(self.tiers.get(warm.tier), "only_kind", None) is not None
            warm.idle_ttl_s = float(MACHINE_IDLE_S) if azure else self._idle_ttl_for(warm, tail_kind)
            excess_s = self._idle_excess_s()
            for other in list(self._warm.values()):
                if (other is not warm and other.shared and other.busy is None and other.sandbox_id is not None
                        and other.tenant == warm.tenant and other.tag == warm.tag
                        and other.placed_kind == warm.placed_kind and other.idle_since is not None):
                    if other.idle_ttl_s is None or other.idle_ttl_s > excess_s:
                        other.idle_ttl_s = excess_s
                        if other.stale(now):
                            self._spawn_free(self._drop_warm(other))
                        else:
                            self._schedule_expire(other, other.idle_since)
        else:
            warm.idle_ttl_s = None
        self._schedule_expire(warm, now)
        self._room_changed()   # wake any same-scope caller waiting in handoff for an idle machine
        self._spawn_free(self._trim_warm())   # the tenant and scope's idle cap, and C

    def _units_to_machines(self, rec: _Call) -> None:
        """A shared call's unit is one machine of it, so a machine that leaves the call gives its unit back at once:
        an idle machine holds none, and ``C`` must never count it twice."""
        held = len(self._call_machines(rec))
        if held < rec.units:
            rec.units = held
            if rec.units:
                self._hold(rec.call_id, rec.call.priority, rec.tenant, rec.units, rec.gpu)
            else:
                self._free(rec.call_id)
            self.ledger.append({**self._call_row(rec), "units": rec.units})
            self._room_changed()

    def _retire_machine(self, warm: _Warm) -> None:
        """A machine that lost its worker or would not start a call leaves the warm set and is deleted: no item is
        seated on it again."""
        owner = self._calls.get(warm.busy) if warm.busy else None
        if self._warm.get(warm.name) is warm:
            del self._warm[warm.name]
        warm.cancel_expire()
        warm.busy, warm.maker = None, None
        self._clear_riders(warm)
        if owner is not None and owner.children and not owner.result.terminal:
            self._units_to_machines(owner)
        if warm.handle and not TierHandle.from_json(warm.handle).deleted_at:
            self._spawn_free(self._delete_warm(warm))

    async def drop_idle(self, tenant: str, tag: str) -> list[str]:
        """Delete the idle warm workers for this tenant and tag immediately. Leave busy workers to their calls."""
        dropped = []
        for warm in list(self._warm.values()):
            if warm.tenant == tenant and warm.tag == tag and warm.busy is None:
                await self._drop_warm(warm)
                dropped.append(warm.name)
        return dropped

    async def _join(self, rec: _Call) -> None:
        """A split capture's parts joined into its one output (module docstring, Joining): the join child made once
        (or found after a restart) and run like an item, then the call settles as it did, with its outputs."""
        join = self._calls.get(rec.joiner) if rec.joiner else None
        if join is None:
            join = self._new_join(rec)
            self._record(join, first=True)
        if not join.result.terminal:
            resumed = join.result.state == "running"
            await self._run(join, resumed=resumed, past_wall=resumed and join.wall_deadline is not None
                            and self.clock() >= join.wall_deadline + WALL_GRACE_S)
        result = join.result
        rec.result = _replace(rec.result, outputs=result.outputs, exit_code=result.exit_code, log_path=result.log_path)
        if result.state == "succeeded":
            await self._settle(rec, "succeeded", None)
        elif result.state == "cancelled":
            await self._settle(rec, "cancelled", None)
        else:
            await self._settle(rec, "failed", result.error or {"code": "OP_FAILED", "message": "the join failed"})

    def _new_join(self, rec: _Call) -> _Call:
        """The join child: the op's ``join`` row over the call's own inputs and each part's staging output as
        ``parts/<index>.mp4`` (a part past the page's end wrote none), with the call's slots and wall."""
        spec = self.ops[self.ops[rec.call.op].join]
        parts = []
        for child_id in rec.children:
            child = self._calls[child_id]
            out = next((o for o in child.result.outputs if o.get("path") == JOIN_PART), None)
            blob = ((child.grants or {}).get("output_blobs") or {}).get(JOIN_PART)
            if out is not None and blob is not None:
                parts.append(Input(name=f"parts/{child.index:03d}.mp4", url=self.staging.url(blob),
                                   sha256=out["sha256"], bytes=int(out["bytes"])))
        params = {key: rec.call.params[key] for key in ("fps",) if key in rec.call.params}
        call = dc_replace(rec.call, op=spec.name, op_version=spec.version, inputs=(*rec.call.inputs, *parts),
                          params={**params, "parts": len(rec.call.items)}, items=(),
                          idempotency_key=f"{rec.call.idempotency_key}#join",
                          wall_s=min(rec.call.wall_s, spec.wall_s_max))
        join = _Call(call=call, tenant=rec.tenant, scope=rec.scope, parent=rec.call_id, joins=True,
                     cancel_requested=rec.cancel_requested,
                     result=RenderResult(call_id=f"{rec.call_id}-join", op=spec.name, op_version=spec.version,
                                         idempotency_key=call.idempotency_key, state="queued",
                                         request_sha256=rec.result.request_sha256, inputs_sha256=inputs_sha256(call),
                                         priority=call.priority, tag=call.tag, created_at=iso(self.clock()),
                                         library=rec.result.library, world=rec.result.world))
        self._calls[join.call_id] = join
        rec.joiner = join.call_id
        return join

    async def _finish_items(self, rec: _Call) -> None:
        """The call settles from its items': cancelled when the call's cancel came before it settled (whatever its
        items report after it: a worker the cancel killed may answer failed, and the items that finished keep their
        outputs) or when every item was cancelled, failed ``ITEMS_FAILED`` when any did not succeed, else succeeded."""
        children = [self._calls[c] for c in rec.children]
        states = [c.result.state for c in children]
        failed = sum(1 for s in states if s == "failed")
        if rec.cancel_requested or all(s == "cancelled" for s in states):
            await self._settle(rec, "cancelled", None)
        elif failed or "cancelled" in states:
            await self._settle(rec, "failed", {"code": "ITEMS_FAILED",
                                               "message": f"{len(states) - states.count('succeeded')} of {len(states)} "
                                                          "items did not succeed; each item's own record says why"})
        else:
            await self._settle(rec, "succeeded", None)

    async def _settle_open_items(self, rec: _Call, state: str, error: dict | None) -> None:
        for child_id in [*rec.children, *([rec.joiner] if rec.joiner else [])]:
            child = self._calls.get(child_id)
            if child is not None and not child.result.terminal:
                await self._settle(child, state, error)

    def _fans_out(self, rec: _Call) -> bool:
        """A GPU call's items run as Batch jobs of its own; a CPU call's, and a session call's, as one child each."""
        return self.ops[rec.call.op].tier == "batch" and not rec.call.session_id

    async def _run_gpu_items(self, rec: _Call) -> None:
        """A GPU call's items as Batch jobs of the call's own, one task an item, on as many nodes as the call holds
        GPU units: a node that finishes an item takes the next without booting again, so the call pays one boot a
        node, not one an item (design-v6 section 9, measure 2). A job holds as many items as one node could run back
        to back inside the tier's ``max_span_s``, and each item's links and deadline cover that whole queue; the rest
        go in the next job. An item that was preempted goes in the next job, at most ``MAX_ATTEMPTS`` times (once when
        the call brings its own slots). The jobs are numbered as the call's attempts (``render-<call>-a<n>``), so the
        last one's handle settles, meters and frees every job before it."""
        tier, spec = self._tier(rec), self.ops[rec.call.op]
        if rec.result.state == "queued":
            rec.result = _replace(rec.result, state="running", started_at=iso(self.clock()))
            self._record(rec)
        await self._precheck_batch_consent(rec, self.ops[rec.call.op])
        allowed = 1 if rec.call.slots is not None else MAX_ATTEMPTS
        per_job = max(1, (int(tier.max_span_s) - int(tier.lead_s)) // (rec.call.wall_s + LINK_MARGIN_S))
        while True:
            if rec.handle is not None and (rec.grants or {}).get("job_open"):
                await self._gpu_job(rec, tier, spec)
            if rec.cancel_requested:
                await self._settle_open_items(rec, "cancelled", None)
                break
            tries = dict((rec.grants or {}).get("tries") or {})
            pending = [self._calls[c] for c in rec.children if not self._calls[c].result.terminal]
            for child in pending:
                if tries.get(child.call_id, 0) >= allowed:
                    await self._settle(child, "failed", {"code": "GPU_PREEMPTED", "message": f"{allowed} attempt(s) "
                                                         "were preempted" + ("; a call with its own slots has one"
                                                                             if rec.call.slots is not None else "")})
            pending = [c for c in pending if not c.result.terminal]
            if not pending:
                break
            await self._gpu_job_submit(rec, tier, spec, pending[:per_job], tries)
        await self._finish_items(rec)

    async def _gpu_job_submit(self, rec: _Call, tier: Any, spec: OpSpec, items: list[_Call],
                              tries: Mapping[str, int]) -> None:
        """Mint the items' calls (an item whose command the op refuses settles failed and costs nothing) and submit
        them as the call's next job."""
        job = rec.attempt + 1 if rec.handle is not None else rec.attempt
        queue_s = (len(items) - 1) * (rec.call.wall_s + LINK_MARGIN_S)
        minted = []
        for child in items:
            child.attempt = job
            try:
                await self._mint(child, spec, tier, queue_s=queue_s)
            except RenderRefusal as refusal:
                await self._settle(child, "failed", self._failure(refusal))
                continue
            minted.append(child)
        if not minted:
            return
        earlier = dict((rec.grants or {}).get("earlier") or {})
        if rec.handle is not None:
            # the job before this one is over: its time joins the call's meters (node time is the tier's, in total)
            done = (await tier.meters(rec.handle)).to_json()
            for key in ("wall_s", "running_s", "gpu_s"):
                if done.get(key) is not None:
                    earlier[key] = round(earlier.get(key, 0.0) + float(done[key]), 3)
        tenant = self._tenant(rec.tenant)
        worker = tier.worker_spec(rec.call, spec, rec.call_id, tenant=tenant.name, name=spec.worker_name(rec.call_id),
                                  image_id=self._image(rec.call, spec), hosts=self._hosts(tenant, spec), hold_s=0)
        handle = await tier.submit_items(rec.call, worker, [dict(c.worker_call or {}) for c in minted],
                                         nodes=max(1, rec.units))
        rec.handle, rec.attempt, rec.dispatched_at = handle, job, self.clock()
        rec.grants = {"lead_s": int(tier.lead_s) + queue_s, "items": [c.call_id for c in minted], "job_open": True,
                      "tries": {**tries, **{c.call_id: tries.get(c.call_id, 0) + 1 for c in minted}},
                      "earlier": earlier}
        for k, child in enumerate(minted):
            child.result = _replace(child.result, worker={"kind": handle.tier, "name": handle.worker, "attempt": job,
                                                          "item": k})
            self._record(child)
        self._record(rec, with_grants=True)
        self._record_batch_job(rec)

    async def _gpu_job(self, rec: _Call, tier: Any, spec: OpSpec) -> None:
        """Poll the call's open job until each of its items is final: an item that exited is collected, a preempted
        one waits for the next job, the other ends settle it. A cancel, or the job's wall, ends the job."""
        handle, ids = rec.handle, list(rec.grants["items"])
        while True:
            if rec.cancel_requested:
                await tier.cancel(handle)
                break
            if await self._poll_once(rec, tier, handle) is None:   # a cancel arrived: the loop's top ends the job
                continue
            states = tier.item_states(handle)
            for child_id, item in zip(ids, states):
                child = self._calls[child_id]
                if child.result.terminal or item.kind in ("queued", "running", "preempted"):
                    continue
                if item.kind == "exited" or (item.kind == "lost" and child.grants
                                             and await self._result_doc(child) is not None):
                    await self._collect(child, spec, tier)
                elif item.kind == "lost":
                    await self._settle(child, "failed", {"code": "WORKER_LOST", "message": "the worker answered no poll"})
                else:
                    await self._settle(child, "failed", {"code": item.error or "WORKER_CREATE_FAILED",
                                                         "message": f"the {tier.name} tier failed the job"})
            if all(s.kind not in ("queued", "running") for s in states):
                break
            deadline = rec.wall_deadline
            if deadline is not None and self.clock() >= deadline + WALL_GRACE_S:
                await tier.cancel(handle)
                for child_id, item in zip(ids, states):
                    if item.kind in ("queued", "running") and not self._calls[child_id].result.terminal:
                        await self._settle(self._calls[child_id], "failed", {
                            "code": "WALL_EXCEEDED", "message": f"no exit {WALL_GRACE_S} s after the job's wall"})
                break
            await self._pause(rec, self.poll_interval_s)
        rec.grants = {**rec.grants, "job_open": False}
        self._record(rec, with_grants=True)
        self._record_batch_job(rec)

    async def _attempts(self, rec: _Call, tier: Any, first: int = 1) -> None:
        """The call's attempts from ``first``: each minted and started (back to the line while the provider has no
        room), then polled; a lost or reclaimed attempt goes to the next one (module docstring, Attempts and
        Takeover), and the outcome is collected."""
        if rec.cancel_requested or rec.result.terminal:
            if not rec.result.terminal:
                await self._settle(rec, "cancelled", None)
            return
        spec = self.ops[rec.call.op]
        # A caller's own slots can be written once, so a call that brings them has one attempt; its caller sends
        # the next one under ``:a2`` with fresh slots.
        most = 1 if rec.call.slots is not None or rec.call.session_id else MAX_ATTEMPTS
        attempt = first
        while True:
            rec.attempt = attempt
            while True:   # a create Azure refuses for room or rate is no attempt: back to the line, then again
                await self._mint(rec, spec, tier)
                if rec.cancel_requested:
                    await self._settle(rec, "cancelled", None)
                    return
                try:
                    await self._start(rec, spec, tier)
                    break
                except CreateRefused as refusal:
                    if not await self._back_in_line(rec, refusal):
                        return
                except NoUnitFree:
                    if not await self._stand_in_line(rec):
                        return
                except LedgerFenced:
                    raise
                except Exception as error:  # noqa: BLE001 - a start in the side pool never decides a call
                    if not rec.side or rec.cancel_requested:
                        raise
                    if not await self._side_start_failed(rec, tier, error):
                        return
                    attempt += 1
                    rec.attempt = attempt
            attempts = most + self._side_attempts(rec)
            outcome = await self._poll_loop(rec, tier, retry_lost=attempt < attempts)
            if outcome == "exited" and rec.side and attempt < attempts and await self._outgrew(rec, tier):
                outcome = "lost"
            if outcome in ("lost", "reclaimed"):
                if not await self._leave_lost(rec, spec):
                    return
                attempt += 1
                continue
            if outcome != "preempted":
                break
            self._record_batch_job(rec)
            if attempt >= attempts:
                await self._settle(rec, "failed", {"code": "GPU_PREEMPTED",
                                                   "message": f"{attempts} attempt(s) were preempted"})
                return
            attempt += 1
        if outcome == "exited":
            await self._collect(rec, spec, tier)

    async def _outgrew(self, rec: _Call, tier: Any) -> bool:
        """Whether an attempt that exited in the side pool did not succeed. Whatever it ended for, the small machine may be
        the cause (a program killed for memory says only that it exited), so the usual machines decide: the attempt is
        recorded, its machine deleted, and the call goes on there (one cancelled meanwhile settles so in the line)."""
        doc = await self._result_doc(rec)
        for _ in range(SIDE_RESULT_READS):
            if doc is not None or rec.cancel_requested:
                break
            await self._pause(rec, self.poll_interval_s)
            doc = await self._result_doc(rec)
        error = doc.get("error") if isinstance(doc, Mapping) else {"code": "UNKNOWN_OUTCOME"}
        code = (error or {}).get("code") or f"exit {doc.get('exit_code') if isinstance(doc, Mapping) else None}"
        if error is None and isinstance(doc, Mapping) and doc.get("exit_code") == 0:
            try:   # a program may lose a child to the memory limit and still exit 0 without the file it named
                WorkerResult.parse(doc, WorkerCall.from_json(rec.worker_call))
                return False
            except RenderRefusal as refusal:
                code = refusal.code
        await self._leave_side(rec, tier, str(code))
        return True

    async def _leave_side(self, rec: _Call, tier: Any, why: str) -> None:
        """A side attempt that did not succeed: its machine deleted, then its row."""
        self._note_attempt(rec, "outgrown", why + await self._stop_attempt(rec, tier))

    async def _rejoin_parent_or_line(self, rec: _Call, spec: OpSpec, why: str) -> bool:
        """Route a call that left the side pool back to its shared parent's ``_seat`` or non-shared parent's unit
        (batch items), else to the line."""
        rec.side, rec.line_since = False, self.clock()
        parent = self._calls.get(rec.parent) if rec.parent is not None else None
        if parent is not None and self._shares(parent):
            if await self._seat(parent, rec, spec) is not None:
                return True
            if parent.cancel_requested:
                await self._settle(rec, "cancelled", None)
            else:
                await self._settle(rec, "failed", dict(parent.create_error or {"code": "WORKER_LOST", "message": why}))
            return False
        if parent is not None and not parent.call.session_id:
            self._record(rec)
            return await self._wait_for_parent_unit(parent, rec, since=rec.line_since, give_back_unit=False)
        return await self._stand_in_line(rec)

    async def _side_start_failed(self, rec: _Call, tier: Any, error: Exception | None) -> bool:
        """A side attempt whose start failed after it was asked for, or that a restart found not started with the pool switched off or its limit past:
        nobody can say whether it made a machine. The pool rests on transient/infra errors, the attempt is on the record as lost, and the call goes on on the
        usual machines, under a number and slots of its own (batch items via ``_seat`` or parent unit, plain calls via ``_stand_in_line``)."""
        if error is not None and self.side is not None and self._should_rest_side(error):
            self.side.rest()
        why = str(getattr(error, "code", None) or type(error).__name__) if error is not None else "its start was never confirmed"
        self._note_attempt(rec, "lost", why + (await self._stop_attempt(rec, tier) if rec.handle is not None else ""))
        return await self._rejoin_parent_or_line(
            rec, self.ops[rec.call.op], "the small machine failed to start and no machine of its call took the item again")

    @staticmethod
    def _next_attempt(rec: _Call) -> int:
        """The number after every attempt on the call's record: a call that stood in line again goes on after them, since
        an attempt's result slot still holds what that attempt wrote."""
        return 1 + max((int(row.get("attempt") or 0) for row in rec.result.attempts), default=0)

    @staticmethod
    def _side_attempts(rec: _Call) -> int:
        """The attempts a call had in the side pool, the one it is on included: beside the usual machines' own number."""
        return len({row.get("attempt") for row in rec.result.attempts if row.get("side")} | ({rec.attempt} if rec.side else set()))

    def _reclaims(self, rec: _Call) -> int:
        """How many of the call's attempts the provider took back."""
        return sum(1 for row in rec.result.attempts if row.get("outcome") == "reclaimed")

    def _takes_over(self, rec: _Call) -> bool:
        """Whether a reclaimed attempt goes to a next one: never for a cancelled call, one with its own slots or one in
        a session, and at most ``RECLAIM_ATTEMPTS`` attempts in all."""
        return (not rec.cancel_requested and rec.call.slots is None and not rec.call.session_id
                and rec.attempt < RECLAIM_ATTEMPTS + self._side_attempts(rec))

    def _note_attempt(self, rec: _Call, outcome: str, signal: str | None = None) -> None:
        """An attempt that ended without its call (``reclaimed`` or ``lost``) on the call's record and its ledger row:
        it is never charged, since a call's meters are its last attempt's (module docstring, Takeover)."""
        handle = rec.handle
        placed = (handle.data.get("placed") or {}) if handle is not None else {}
        row = {"attempt": rec.attempt, "outcome": outcome, "signal": signal,
               "worker": handle.worker if handle is not None else None,
               "sandbox_id": handle.ref if handle is not None else None,
               "provisioning": placed.get("provisioning"),
               "started_at": iso(handle.started_at) if handle is not None and handle.started_at else None,
               "ended_at": iso(handle.finished_at if handle is not None and handle.finished_at else self.clock()),
               "charged": False, **({"side": True} if rec.side else {})}
        rec.result = _replace(rec.result, attempts=(*rec.result.attempts, row))
        self.ledger.append(self._call_row(rec))

    async def _leave_lost(self, rec: _Call, spec: OpSpec) -> bool:
        """A worker lost under an attempt that has another (module docstring, Attempts; 21 Nov 2026: a deleted
        sandbox failed its call ``WORKER_LOST`` on attempt 1 and no attempt 2 ran). The lost box leaves the warm set
        and is deleted, never reused: a warm state is forgotten, a shared machine retired (an item's call gives its
        unit back), a ``tree`` op's warm worker dropped. The next attempt then mints fresh slots under its own attempt
        number, so nothing the lost attempt wrote is ever read. An item of a shared call takes a seat on another machine
        of its call as its siblings do; a plain call that rode another call's machine with no unit of its own stands
        in line again in its place. False once the call settled meanwhile (cancelled, no machine, its line's hour)."""
        handle = rec.handle
        self._record_worker(rec)
        warm = self._warm.get(handle.worker)
        if handle.data.get("state"):
            if warm is not None and warm.busy == rec.call_id:
                self._forget_state(warm)
        elif handle.data.get("shared"):
            if warm is not None and warm.shared:
                self._retire_machine(warm)
            rec.machine = None
        elif warm is not None and warm.busy == rec.call_id:   # a ``tree`` op's warm worker: its tree is not trusted
            del self._warm[warm.name]
            warm.busy, warm.handle = None, handle.to_json()
            if handle.deleted_at is None:
                self._spawn_free(self._delete_warm(warm))
        rec.handle, rec.dispatched_at = None, None
        if rec.side:   # it held no unit there: batch items return to their parent's seats; plain calls stand in line
            return await self._rejoin_parent_or_line(
                rec, spec, "the worker was lost and no machine of its call took the item again")
        parent = self._calls.get(rec.parent) if rec.parent is not None else None
        if parent is not None and self._shares(parent):
            if await self._seat(parent, rec, spec) is not None:
                return True
            if parent.cancel_requested:
                await self._settle(rec, "cancelled", None)
            else:
                await self._settle(rec, "failed", dict(parent.create_error or {
                    "code": "WORKER_LOST", "message": "the worker was lost and no machine of its call took the item again"}))
            return False
        if parent is None and handle.data.get("shared") and not rec.units:
            return await self._stand_in_line(rec)
        return True

    @staticmethod
    def _attempt_worker(rec: _Call, spec: OpSpec) -> str:
        """The name of the worker a call's attempt makes: the op's name for the call (``OpSpec.worker_name``), with
        ``-a<n>`` after it from the second attempt, so a lost worker's retry never reattaches by name to the box it lost
        (the ACA tier reattaches a box that carries the name before it creates one)."""
        name = spec.worker_name(rec.call_id)
        return name if rec.attempt == 1 else f"{name}-a{rec.attempt}"

    async def _continue(self, rec: _Call, tier: Any) -> None:
        """A running call after a restart: regain the handle when none was recorded, then poll on."""
        spec = self.ops[rec.call.op]
        if self._gone_check is not None and not self._gone_check.done():
            await asyncio.shield(self._gone_check)
        if rec.result.terminal:   # its machine was gone and no next attempt could run: settled WORKER_LOST
            return
        signal = self._gone_over.pop(rec.call_id, None)
        if signal is not None:   # its machine was gone at the restart: taken over (module docstring, Takeover)
            self._note_attempt(rec, "lost", signal)
            if await self._leave_lost(rec, spec):
                await self._attempts(rec, tier, first=rec.attempt + 1)
            return
        if rec.handle is None:
            if rec.worker_call is None:
                await self._attempts(rec, tier, first=self._next_attempt(rec))
                return
            if rec.side and (self.side is None or not self.side.machines):
                if await self._side_start_failed(rec, tier, None):
                    await self._attempts(rec, tier, first=self._next_attempt(rec))
                return
            try:
                await asyncio.wait_for(self._start(rec, spec, tier, resumed=True), self._resumed_start_s(tier))
            except CreateRefused as refusal:   # nothing was made: back to the line, then a fresh start
                if await self._back_in_line(rec, refusal):
                    await self._attempts(rec, tier, first=self._next_attempt(rec))
                return
            except NoUnitFree:
                if await self._stand_in_line(rec):
                    await self._attempts(rec, tier, first=self._next_attempt(rec))
                return
            except LedgerFenced:
                raise
            except Exception as error:  # noqa: BLE001 - a start in the side pool never decides a call
                if rec.side and not rec.cancel_requested:
                    if await self._side_start_failed(rec, tier, error):
                        await self._attempts(rec, tier, first=self._next_attempt(rec))
                    return
                if not isinstance(error, asyncio.TimeoutError):
                    raise
                await self._settle(rec, "failed", {"code": "WORKER_LOST", "message": (
                    "the worker did not start again after the gateway restarted")})
                return
        # An attempt in the side pool goes on to the usual machines after a restart as it would have before it.
        again = rec.side and rec.call.slots is None and rec.attempt < MAX_ATTEMPTS + self._side_attempts(rec)
        outcome = await self._poll_loop(rec, tier, retry_lost=again)
        if outcome == "exited" and again and await self._outgrew(rec, tier):
            outcome = "lost"
        if outcome == "preempted":
            self._record_batch_job(rec)
            await self._settle(rec, "failed", {"code": "GPU_PREEMPTED", "message": "preempted after a restart"})
        elif outcome in ("lost", "reclaimed"):   # taken over as before the restart (module docstring, Takeover)
            if await self._leave_lost(rec, spec):
                await self._attempts(rec, tier, first=rec.attempt + 1)
        elif outcome == "exited":
            await self._collect(rec, spec, tier)

    def _resumed_start_s(self, tier: Any) -> float:
        """How long a resumed call's start may take before it settles ``WORKER_LOST``: the tier's ``lead_s`` (a GPU
        node's ``allocate_s + boot_s``), never under ``RESUME_START_MIN_S``."""
        if self.resume_start_s is not None:
            return self.resume_start_s
        return float(max(int(getattr(tier, "lead_s", 0) or 0), RESUME_START_MIN_S))

    async def _after_wall(self, rec: _Call, tier: Any) -> None:
        """A resumed call whose wall has passed: the result is read once, and a result the worker left is collected;
        with none, the worker is removed and the call settles ``WALL_EXCEEDED``. An attempt in the side pool goes on
        as it would have before the restart."""
        if rec.side and not rec.cancel_requested:
            if rec.handle is not None:
                await self._continue(rec, tier)
            elif await self._side_start_failed(rec, tier, None):   # the engine stopped in the middle of its start
                await self._attempts(rec, tier, first=self._next_attempt(rec))
            return
        spec = self.ops[rec.call.op]
        if rec.handle is not None and rec.grants and await self._result_doc(rec) is not None:
            await self._collect(rec, spec, tier)
            return
        error = None
        if rec.handle is not None:
            try:
                await tier.cancel(rec.handle)
            except Exception as cancel_error:  # noqa: BLE001 - the call settles; the next hygiene pass removes it
                error = f"{type(cancel_error).__name__}: {str(cancel_error)[:200]}"
        await self._settle(rec, "failed", {"code": "WALL_EXCEEDED",
                                           "message": "the wall passed before the gateway resumed the call"},
                           cancel_error=error)

    async def _result_doc(self, rec: _Call) -> Any:
        try:
            raw = await self.staging.read(rec.grants["result_blob"])
            return json.loads(raw) if raw and raw.strip() else None
        except (ValueError, KeyError, TypeError):
            return None

    async def _mint(self, rec: _Call, spec: OpSpec, tier: Any, *, queue_s: int = 0) -> None:
        """Input links and output slots, minted when the worker is about to start: the tenant's own staging inputs
        signed again, inputs on its registered hosts passed through, any other input copied into staging; the
        caller's slots or ``slot_count`` staging slots; the result slot. Then the op's own command builder sees the
        call, so a refusal it makes costs no worker. ``queue_s`` is how long the item may wait behind others on its
        node (a GPU job's), added to the tier's lead."""
        call, tenant = rec.call, self._tenant(rec.tenant)
        lead_s = int(tier.lead_s) + int(queue_s)
        ttl = lead_s + call.wall_s + LINK_MARGIN_S
        # a scene session's call names no inputs (it reads the loaded scene); a model session's call brings its own
        signed, minted = await self._signed_inputs(tenant.name, call.inputs, rec.result.library, call.scope,
                                                   call.world, ttl)
        pushed, removed, held, held_version = await self._world_push(rec, ttl) if call.session_id else ((), (), None, None)
        signed, minted = (*signed, *pushed), minted | {i.name for i in pushed}
        caller = rec.scope
        inputs = await self._stage(tenant, signed, minted, ttl, scope=rec.call_id, deadline_s=call.wall_s,
                                   caller_scope=caller)
        await self._check_consent_pre_vm(rec, spec, inputs=inputs)
        await self._read_scene_work(rec, spec, inputs)
        marker = f"/{rec.call_id}/a{rec.attempt}/"
        prior_append = any(
            s.get("kind") == "azure_append" and marker in str(s.get("blob") or "")
            for s in ((getattr(rec, "grants", None) or {}).get("slots") or ())
        )
        if call.slots is not None:
            slots = [{"url": s.url, "kind": s.kind, "max_bytes": OUTPUT_MAX_BYTES, "id": s.id} for s in call.slots]
        elif (rec.side or prior_append) and callable(getattr(self.staging, "append_output_slots", None)):
            slots = await self.staging.append_output_slots(tenant.name, rec.call_id, rec.attempt, spec.slot_count, ttl,
                                                           scope=caller)
        else:
            slots = await self.staging.output_slots(tenant.name, rec.call_id, rec.attempt, spec.slot_count, ttl,
                                                    scope=caller)
        result_slot = await self.staging.result_slot(rec.call_id, rec.attempt, ttl)
        try:   # an op that needs weights no image carries: their links, or a refusal that costs no worker
            weights = (await asyncio.to_thread(self.weights.links, call.op, ttl)
                       if self.weights is not None and uses_mirrored_weights(call.op, call.params) else ())
        except NotMirrored as error:
            raise RenderRefusal("OP_NOT_ALLOWED", str(error), 503) from None
        now = self.clock()
        hosts = self._hosts(tenant, spec)
        session_id = call.session_id
        worker_call = WorkerCall.build(call_id=rec.call_id, attempt=rec.attempt, op=call.op, op_version=call.op_version,
                                       spec=spec, params=call.params, members=call.members, wall_s=call.wall_s,
                                       inputs=inputs, slots=slots, result_slot=result_slot,
                                       egress=egress_triple(hosts) if self.tiers[spec.tier].egress_wall else None,
                                       now=now,
                                       lead_s=lead_s, session_id=session_id, removed=removed, weights=weights)
        if not session_id or call.inputs:   # the op's own builder refuses what it will not run, before any worker
            try:   # as the image the row names carries it (its MANIFEST.json row); the worker builds from its own
                spec.command(CarriedCall(worker_call, self.carries(spec.image)))
            except ValueError as error:
                raise RenderRefusal("BAD_REQUEST", f"{call.op}: {error}", 400) from None
        staged = {i["name"]: self.staging.blob_of(i["url"], tenant.name, caller) for i in inputs}
        rec.grants = {"slots": [{"id": s.get("id"), "blob": s.get("blob"), "kind": s["kind"]} for s in slots],
                      "result_blob": result_slot["blob"], "lead_s": lead_s,
                      "staged": {name: blob for name, blob in staged.items() if blob and blob.startswith("in/")}}
        if held is not None:   # what the live scene holds once this exec has run (_world_saved takes it)
            rec.grants["held"] = held
        if held_version is not None:
            rec.grants["held_version"] = held_version
        rec.worker_call = worker_call.to_json()
        rec.dispatched_at = now
        rec.handle = None
        rec.result = _replace(rec.result, state="running", started_at=rec.result.started_at or iso(now),
                              code_sha256=(worker_call.code or {}).get("sha256"))
        self._record(rec, with_grants=True)

    async def _world_push(self, rec: _Call, ttl: int) -> tuple[tuple[Input, ...], tuple[str, ...],
                                                                dict[str, str] | None, int | None]:
        """A world writer's ``exec`` or render (every call but a ``save``; since 10 Dec 2026 a render loads the head's
        changed files by itself), or any ``work`` session call, brings the live session the world's files it does
        not hold (R5, S5): the head now beside what the session holds, the scene's own path left out. Each changed and
        added file is an input signed by its hash, each removed path is named for the worker to delete, the third value
        is what the session then holds, and the fourth is the head version synced. The head version and what it
        brought are kept as ``rec.brought`` for a render's result (``_world_rendered``)."""
        sess = self._sessions.get(rec.call.session_id)
        world = sess.rec.world if sess is not None else None
        is_work = sess is not None and SESSION_FAMILIES.get(sess.request.op_family, {}).get("kind") == "world"
        if (world is None or not world.get("writer") or world.get("detached") or self.worlds is None
                or (not is_work and rec.call.params == {"save": True})):
            return (), (), None, None
        scope, loop = sess.request.scope, asyncio.get_running_loop()
        head = await loop.run_in_executor(None, lambda: self.worlds.record(rec.tenant, scope, world["id"], None))
        stale = self._stale(sess, head["files"])
        rec.brought = (head["version"], stale)
        if not stale:
            return (), (), None, head["version"] if is_work else None
        rows = {f["path"]: f for f in head["files"]}
        bring = [rows[p] for p in (*stale.get("changed", ()), *stale.get("added", ()))]
        pushed = await loop.run_in_executor(None, lambda: tuple(
            Input(name=f["path"], url=self.worlds.link(rec.tenant, scope, f["sha256"], ttl), sha256=f["sha256"],
                  bytes=int(f["bytes"])) for f in bring))
        removed = tuple(stale.get("removed", ()))
        held = {**self._scene_holds(sess), **{f["path"]: f["sha256"] for f in bring}}
        for path in removed:
            held.pop(path, None)
        return pushed, removed, held, head["version"] if is_work else None

    async def _signed_inputs(self, tenant: str, inputs: tuple[Input, ...], library: Sequence[Mapping[str, Any]],
                             scope: str | None, world: WorldLoad | None,
                             ttl: int) -> tuple[tuple[Input, ...], frozenset[str]]:
        """The inputs with a fresh link for each one named by library address and each file of the world loaded,
        signed by the hash frozen at acceptance (a link lives the attempt's wall, not the call's), and the names of
        those the engine signed; ``LIBRARY_TAKEN_DOWN`` for a library file taken down since. The library's and the
        worlds' links are on the staging host, so the worker reads them directly (``_stage``)."""
        refs = ({row["name"]: row["ref"] for row in library if row.get("via") == "ref"}
                if self.library is not None else {})
        paths = set(world.paths) if world is not None else set()
        if not refs and not paths:
            return inputs, frozenset()

        def sign(i: Input) -> Input:
            if i.name in refs:
                return dc_replace(i, url=self.library.sign_file(i.sha256, ttl, ref=refs[i.name]))
            if i.name in paths:
                return dc_replace(i, url=self.worlds.link(tenant, scope, i.sha256, ttl))
            return i
        signed = await asyncio.get_running_loop().run_in_executor(None, lambda: tuple(sign(i) for i in inputs))
        return signed, frozenset(i.name for i in inputs if i.name in refs or i.name in paths)

    async def _stage(self, tenant: Tenant, inputs: Sequence[Input], minted: frozenset[str] | set[str], ttl: int, *,
                     scope: str, deadline_s: float, caller_scope: Any) -> list[dict[str, Any]]:
        """Every input as the worker reads it, in order: the library and world links the engine signed itself
        (``minted``) as they are, and the caller's own through ``staging.stage_inputs``, which refuses any of them
        into the engine's storage that is not the caller's own staging (``foreign``): one rule, no pass-through."""
        staged = iter(await self.staging.stage_inputs(tenant.name, [i for i in inputs if i.name not in minted],
                                                      set(tenant.blob_hosts), ttl, scope=scope, deadline_s=deadline_s,
                                                      caller_scope=caller_scope))
        return [i.to_json() if i.name in minted else next(staged) for i in inputs]

    def _hosts(self, tenant: Tenant, spec: OpSpec | None = None) -> tuple[str, ...]:
        """The hosts a worker of this row may reach: the staging host and the tenant's stores (``blob`` egress); a
        ``public-video`` row reaches the staging host (its output slots) and the public video hosts its row names, never
        the tenant's stores (``ops.egress_hosts``)."""
        if spec is not None and spec.egress == PUBLIC_VIDEO:
            return egress_hosts(spec, self.staging.host)
        return tuple(sorted({self.staging.host, *tenant.blob_hosts}))

    def _image(self, call: RenderCall, spec: OpSpec) -> str | None:
        return call.image_id or self.images.get(spec.image)

    async def _check_consent_pre_vm(self, rec: _Call, spec: OpSpec,
                                    inputs: Sequence[Mapping[str, Any]] | None = None) -> None:
        """Validate ``render.consent.v1`` staged records before booting any VM (eliminates cold boots on bad consent)."""
        req = consent_requirement(spec.name, rec.call.params)
        if req is None:
            return
        required_inputs, roles = req
        consent_name = rec.call.params.get("consent")
        if not consent_name:
            raise RenderRefusal("BAD_REQUEST",
                                "CONSENT_REQUIRED: params.consent is the render.consent.v1 record of the people involved",
                                400)
        if inputs is not None:
            by_name: dict[str, tuple[str, str | None]] = {
                str(i["name"]): (str(i["url"]), i.get("sha256")) for i in inputs if "name" in i and "url" in i
            }
        else:
            by_name = {i.name: (i.url, i.sha256) for i in rec.call.inputs}
        consent_entry = by_name.get(str(consent_name))
        if consent_entry is None:
            return
        blob = self.staging.blob_of(consent_entry[0], rec.tenant, rec.scope)
        if blob is None:
            return
        reader = getattr(self.staging, "read", None)
        if not callable(reader):
            return
        try:
            raw = reader(blob)
            if inspect.isawaitable(raw):
                raw = await raw
        except Exception:  # noqa: BLE001 - transient/missing staging read falls through to normal INPUT_UNREADABLE
            return
        if raw is None:
            return
        input_hashes: dict[str, str] = {}
        for param_key in required_inputs:
            val = rec.call.params.get(param_key)
            if not val:
                continue
            entry = by_name.get(str(val))
            if entry is None or not entry[1]:
                return   # missing input or hash: let normal input validation / worker check handle it
            input_hashes[param_key] = str(entry[1])
        refusal = check_consent_bytes(raw, input_hashes, required_inputs, roles)
        if refusal is not None:
            code, reason = refusal
            raise RenderRefusal("BAD_REQUEST", f"{code}: {reason}", 400)

    async def _precheck_batch_consent(self, rec: _Call, spec: OpSpec) -> None:
        """Pre-check staged consent records across batch children before booting any VM, and read their previs scenes."""
        if spec.name == "previs.render":
            await asyncio.gather(*(self._read_scene_work(self._calls[c], spec) for c in rec.children if c in self._calls))
        if not rec.children or consent_requirement(spec.name, rec.call.params) is None:
            return
        for child_id in rec.children:
            child = self._calls.get(child_id)
            if child is None or child.result.terminal:
                continue
            try:
                await self._check_consent_pre_vm(child, spec)
            except RenderRefusal as refusal:
                await self._settle(child, "failed", self._failure(refusal))

    def _handoff_snapshot(self, rec: _Call, spec: OpSpec) -> tuple[list[_Warm], list[_Warm]]:
        """Return ``(up_vms, booting_vms)`` for compatible same-tenant/scope/image/class shared VMs."""
        scope, image = self._scope(rec.call), self._image(rec.call, spec)
        up: list[_Warm] = []
        booting: list[_Warm] = []
        for warm in self._warm.values():
            if not (warm.shared and not warm.abandoned and not warm.draining
                    and warm.tenant == rec.tenant and warm.tag == scope
                    and warm.image_id == image and warm.cls == spec.cls):
                continue
            if warm.busy == rec.call_id or rec.call_id in warm.riders:
                continue
            if not warm.matches_policy(rec.call):
                continue
            if warm.sandbox_id is not None:
                if warm.runs(spec) and self._kind_compatible(warm, rec.call, spec):
                    up.append(warm)
            elif warm.runs(spec):
                booting.append(warm)
        return up, booting

    def _handoff_candidates(self, rec: _Call, spec: OpSpec) -> tuple[bool, bool]:
        """Return ``(has_any, has_booting)`` for compatible same-tenant/scope/image/class shared VMs."""
        up, booting = self._handoff_snapshot(rec, spec)
        return bool(up or booting), bool(booting)

    def _has_handoff_candidate(self, rec: _Call, spec: OpSpec) -> bool:
        """Whether a compatible same-tenant/scope/image/class shared VM is active or booting and could free a slot."""
        return self._handoff_candidates(rec, spec)[0]

    async def _wait_for_handoff(self, rec: _Call, spec: OpSpec, *, prefer_vm: bool = True) -> tuple[str, str] | None:
        """Before cold-booting a VM on a cold-boot tier, claim any live idle/busy seat or wait briefly for an
        active/booting same-scope VM to free a slot, waking immediately on ``_room_changed()``.

        Uses ``_handoff_boot_wait_s`` while a compatible candidate with expected room is still booting, and
        ``_saturated_seat_wait_s`` when compatible active warm VMs are saturated with a small overflow backlog.
        Genuinely large bursts (``backlog > max(2, capacity)`` below ``WAVE_CAP``) return ``None`` immediately so
        parallel fanout scales out without stalling.
        """
        handoff_s = self._handoff_wait_s(spec, rec.call)
        if handoff_s <= 0 or rec.parent is not None or rec.machine is not None:
            return None
        kind = self._target_kind(spec, rec.call)
        sat_env = (f"RENDER_SATURATED_SEAT_WAIT_{kind.upper()}_S" in os.environ
                   or "RENDER_SATURATED_SEAT_WAIT_S" in os.environ)
        ho_env = (f"RENDER_HANDOFF_WAIT_{kind.upper()}_S" in os.environ
                  or "RENDER_HANDOFF_WAIT_S" in os.environ)
        if sat_env:
            up_wait_s = self._saturated_seat_wait_s(spec, rec.call)
        elif ho_env:
            up_wait_s = handoff_s
        else:
            up_wait_s = min(handoff_s, self._saturated_seat_wait_s(spec, rec.call))
        boot_wait_s = self._handoff_boot_wait_s(spec, rec.call, handoff_s)
        waiter_key = (rec.tenant, self._scope(rec.call), self._image(rec.call, spec), spec.cls, kind)
        started = self.clock()
        self._handoff_waiters[rec.call_id] = waiter_key
        try:
            async with self._room:
                while not rec.cancel_requested:
                    idle_cand = self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=prefer_vm)
                    if idle_cand is not None:
                        if not rec.units:
                            try:
                                self._take_unit(rec, spec)
                            except RenderRefusal:
                                idle_cand = None
                        if idle_cand is not None:
                            idle = self._take_idle_machine(rec, spec, owner=rec.call_id, prefer_vm=prefer_vm)
                            if idle is not None:
                                self._add_rider(idle, rec, spec)
                                rec.machine = idle.name
                                rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
                                self._record(rec)
                                return idle.name, idle.sandbox_id
                    seat = self._busy_seat(rec.tenant, rec.call, spec)
                    if seat is not None and seat.sandbox_id is not None:
                        self._ride(seat, rec, spec)
                        return seat.name, seat.sandbox_id
                    up, booting = self._handoff_snapshot(rec, spec)
                    if not up and not booting:
                        return None
                    active = up + booting
                    cap = self._wave_cap_for(spec, rec.call)
                    capacity = sum(self._warm_slot_capacity(w, spec, rec.call) for w in active)
                    overflow_limit = max(2, capacity)
                    backlog = sum(1 for k in self._handoff_waiters.values() if k == waiter_key)
                    if backlog > overflow_limit and (cap is None or len(active) < cap):
                        return None
                    boot_has_room = any(len(w.riders) < self._warm_slot_capacity(w, spec, rec.call) for w in booting)
                    deadline_s = boot_wait_s if (booting and (not up or boot_has_room)) else up_wait_s
                    remaining = (started + deadline_s) - self.clock()
                    if remaining <= 0:
                        return None
                    try:
                        await asyncio.wait_for(self._room.wait(), remaining)
                    except asyncio.TimeoutError:
                        up, booting = self._handoff_snapshot(rec, spec)
                        if not up and not booting:
                            return None
                        boot_has_room = any(
                            len(w.riders) < self._warm_slot_capacity(w, spec, rec.call) for w in booting
                        )
                        deadline_s = boot_wait_s if (booting and (not up or boot_has_room)) else up_wait_s
                        if self.clock() >= started + deadline_s:
                            return None
        finally:
            self._handoff_waiters.pop(rec.call_id, None)
        return None

    async def _start(self, rec: _Call, spec: OpSpec, tier: Any, *, resumed: bool = False) -> None:
        """``resumed``: a start cut by a restart. A call that holds a unit may have its own machine made already, with
        its work on it and no row that says so: it goes to that machine by name and shares no other."""
        if rec.call.session_id:
            sess = self._sessions.get(rec.call.session_id)
            if sess is None or sess.handle is None or not sess.rec.open:
                raise RenderRefusal("SESSION_CLOSED", f"session {rec.call.session_id} is not open", 409)
            rec.handle = await tier.submit_session_call(sess.handle, dict(rec.worker_call or {}))
        elif not await self._start_on_state(rec, spec, tier):
            tenant = self._tenant(rec.tenant)
            # module docstring, Takeover; training and limits.provisioning="spot" stay on Spot
            training = rec.call.priority == TRAINING
            spot_only = training or rec.call.provisioning == "spot"
            on_demand = self._reclaims(rec) >= RECLAIMS_TO_ON_DEMAND and not spot_only
            reuse = not on_demand and not training and not (resumed and rec.units)   # spot_only checks matches_policy
            prefer_vm = True
            while True:
                await self._machine_up(rec)
                if reuse and self._ride_a_start(rec, spec, prefer_vm=prefer_vm):
                    continue
                if (reuse and rec.parent is None and rec.machine is None and self._shares(rec)
                        and self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=prefer_vm) is None
                        and self._has_handoff_candidate(rec, spec)):
                    handoff = await self._wait_for_handoff(rec, spec, prefer_vm=prefer_vm)
                    if rec.cancel_requested:
                        raise RenderRefusal("WORKER_CREATE_FAILED", "the call was cancelled while waiting for a warm machine", 409)
                    if handoff is not None:
                        name, sandbox_id = handoff
                    else:
                        name, sandbox_id = self._pick_worker(rec, spec, reuse=reuse, prefer_vm=prefer_vm)
                else:
                    name, sandbox_id = self._pick_worker(rec, spec, reuse=reuse, prefer_vm=prefer_vm)
                taken = self._warm.get(name)
                if taken is not None and taken.creating is not None and not taken.creating.done():
                    await asyncio.shield(taken.creating)
                    sandbox_id = taken.sandbox_id
                    if self._warm.get(name) is not taken:   # its create failed: this call makes the worker itself
                        self._warm[name] = taken
                if sandbox_id is None:
                    await self._trimmed()   # a create: the idle boxes leaving for it go first
                try:
                    worker = self._scoped(self._reused(rec, tier.worker_spec(
                        rec.call, spec, rec.call_id, tenant=tenant.name, name=name, image_id=self._image(rec.call, spec),
                        hosts=self._hosts(tenant, spec), hold_s=rec.call.hold_s, sandbox_id=sandbox_id), warm=taken), rec.scope)
                    if sandbox_id is None:
                        policy_labels: dict[str, str] = {**self._work_label(rec, spec), **self._berth_labels(rec, spec)}
                        if on_demand:
                            policy_labels["provisioning"] = "standard"
                        elif spot_only:
                            policy_labels["provisioning"] = "spot"
                        if rec.call.max_gpu == "l4":
                            policy_labels["max_gpu"] = "l4"
                        if rec.side and self.side is not None:
                            labels_for = getattr(self.side, "labels_for", None)
                            policy_labels.update(
                                labels_for(spec, rec.call, self._hosts(tenant, spec), self._cpu_gib(spec),
                                           self._scripts.get(self._script_key(tenant.name, rec.call) or ("", "")))
                                if callable(labels_for) else self.side.label
                            )
                            if worker.shared or not worker.one_use:
                                # Side containers run one call each; non-one_use skips settle()->delete()->_try_park() and leaks the box.
                                worker = dc_replace(worker, shared=False, one_use=True)
                        if policy_labels:
                            worker = dc_replace(worker, labels={**worker.labels, **policy_labels})
                    await self._submit_answered(rec, tier, worker, "standard" if on_demand else "spot" if spot_only else None)
                    break
                except ValueError as error:
                    self._drop_failed_start(name, rec, worker_gone=False)
                    raise RenderRefusal("WORKER_CREATE_FAILED", str(error), 503) from None
                except RenderRefusal as refusal:
                    # a cancelled call never takes down a machine other calls still run on
                    others = taken is not None and rec.cancel_requested and bool(set(taken.riders) - {rec.call_id})
                    dropped = self._drop_failed_start(name, rec, worker_gone=not others)
                    if (sandbox_id is None and not rec.cancel_requested and not rec.side and rec.parent is None
                            and reuse and self._shares(rec)
                            and (isinstance(refusal, CreateRefused) or refusal.code == "WORKER_CREATE_FAILED")
                            and self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=False) is not None):
                        if isinstance(refusal, CreateRefused):
                            self._azure_full(rec, refusal)
                        prefer_vm = False
                        continue
                    if isinstance(refusal, CreateRefused):
                        raise   # Azure has no room now: ``_attempts`` puts the call back in line
                    if sandbox_id is not None and refusal.code == "WORKER_CREATE_FAILED":
                        # the warm worker or machine this call was to reuse is gone, or alive but would not start the
                        # call (the tier reattaches by id and never makes another, nor deletes a box it did not make):
                        # it is deleted, so no box runs outside ``C``, and a worker of its own costs time, never a
                        # result
                        if dropped is not None and dropped.handle:
                            self._spawn_free(self._delete_warm(dropped))
                        if rec.cancel_requested:
                            raise   # settled ``cancelled`` (``_run_held``): no other machine is made for it
                        reuse = False
                        rec.result = _replace(rec.result, worker={k: v for k, v in rec.result.worker.items()
                                                                  if k != "reused"})
                        continue
                    if sandbox_id is None and rec.parent is not None and rec.parent in self._calls:
                        parent = self._calls[rec.parent]
                        parent.create_failures += 1
                        parent.create_error = self._failure(refusal)
                        self._room_changed()
                    rec.result = _replace(rec.result, egress={"refused": refusal.code, "message": refusal.message})
                    raise
                except BaseException:
                    self._drop_failed_start(name, rec, worker_gone=False)
                    raise
        elif rec.parent is None and rec.machine is not None:
            # it runs on a state, not on the machine it was seated on: it leaves that machine now, or it would inherit
            # it once settled and nothing would ever release it (19 Dec 2026: a machine left on 11 min for the sweeper)
            seat, rec.machine = self._warm.get(rec.machine), None
            if seat is not None and seat.shared:
                self._leave_machine(rec, seat)
                self._room_changed()
        rec.full_tries, rec.full_since = 0, None   # a start ends a run of Azure's refusals, for its call too
        if rec.parent is not None and rec.parent in self._calls:
            self._calls[rec.parent].full_tries, self._calls[rec.parent].full_since = 0, None
        self._record_worker(rec)
        self._record(rec)

    def _note_started(self, rec: _Call, spec: OpSpec, name: str, provisioning: str | None) -> None:
        """The machine a call just started on, as the engine keeps it: its id, its kind and how it was bought."""
        warm = self._warm.get(name)
        if warm is None or rec.handle is None:
            return
        if not spec.one_use or (warm.shared and not warm.handle):
            warm.sandbox_id, warm.handle = rec.handle.ref, rec.handle.to_json()
            warm.maker = None
        self._note_placed(warm, rec.handle)
        warm.provisioning = warm.provisioning or provisioning
        if rec.call.max_gpu is not None:
            warm.max_gpu = rec.call.max_gpu
        if warm.shared:
            self._room_changed()   # plain calls and batch siblings seated/waiting wake now

    async def _submit_answered(self, rec: _Call, tier: Any, worker: Any, provisioning: str | None) -> None:
        """The tier's ``submit``, waited for no longer than ``START_ANSWER_S`` says and, once the call is cancelled, only
        ``START_CANCEL_S`` more: a start that never answers is refused ``WORKER_CREATE_FAILED``, as one that failed. A
        start given up that answers after all is undone (``_undo_late_start``)."""
        loop = asyncio.get_running_loop()
        limit = self.poll_answer_s if worker.sandbox_id is not None else max(self.start_answer_s, float(tier.lead_s or 0))
        ends, cancelled, given_up = loop.time() + limit, False, False

        async def submit() -> TierHandle:
            handle = await tier.submit(rec.call, worker, dict(rec.worker_call or {}))
            if not given_up:
                rec.handle = handle   # with its machine, in the step the start answers: no reader sees one without the other
                self._note_started(rec, self.ops[rec.call.op], worker.name, provisioning)
            return handle
        start = asyncio.ensure_future(submit())
        try:
            while not start.done():
                if rec.cancel_requested and not cancelled:
                    cancelled, ends = True, min(ends, loop.time() + self.start_cancel_s)
                left = ends - loop.time()
                if left <= 0:
                    break
                woken = asyncio.ensure_future(rec.wake.wait())
                await asyncio.wait({start, woken}, timeout=left, return_when=asyncio.FIRST_COMPLETED)
                woken.cancel()
                if not start.done():
                    rec.wake.clear()
        except asyncio.CancelledError:
            start.cancel()
            raise
        if start.done():
            start.result()   # its handle is on the call; its refusal is raised
            return
        given_up = True
        start.add_done_callback(lambda late: self._undo_late_start(tier, late))
        raise RenderRefusal("WORKER_CREATE_FAILED", f"{worker.name}: the start did not answer" + (
            " and the call was cancelled" if cancelled else f" in {limit:g} s"), 504)

    def _undo_late_start(self, tier: Any, late: asyncio.Future) -> None:
        """A start its call had given up came back: the run is stopped on a machine other calls still hold, and any other
        machine is deleted, so nothing runs that no call names."""
        if late.cancelled() or late.exception() is not None:
            return
        handle = late.result()

        async def undo() -> None:
            try:
                await (tier.cancel(handle) if handle.worker in self._warm else tier.delete(handle))
            except Exception:  # noqa: BLE001 - its own auto-delete, or the next sweep, removes it
                return
            self.ledger.append({"kind": "worker", **handle.worker_record()})
        self._spawn_free(undo())

    def _ride(self, seat: _Warm, rec: _Call, spec: OpSpec) -> None:
        """A plain call takes a seat on its scope's busy machine and gives back the unit it held."""
        self._add_rider(seat, rec, spec)
        rec.machine = seat.name
        rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
        if rec.units:
            self._held.pop(rec.call_id, None)
            self._held_since.pop(rec.call_id, None)
            rec.units = 0
            self._room_changed()
        self.ledger.append({**self._call_row(rec), "units": 0})   # said, or a restart counts the unit it gave back

    def _ride_a_start(self, rec: _Call, spec: OpSpec, *, prefer_vm: bool = True) -> bool:
        """A plain call without a machine takes a seat on one that another call of its scope is starting, as at its submit.
        Calls sent at the same moment each get a unit before any of them has a machine, so each made its own: a new
        customer's watch sends three, and a big machine's start took 153 s (23 Dec 2026). On Google ``_wait_for_handoff``
        does this."""
        if (rec.parent is not None or rec.machine is not None or not self._shares(rec) or not self._packs(spec)
                or self._cold_boot(spec)
                or self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=prefer_vm) is not None):
            return False
        seat = self._busy_seat(rec.tenant, rec.call, spec)
        if seat is None or seat.sandbox_id is not None:
            return False
        self._ride(seat, rec, spec)
        return True

    async def _machine_up(self, rec: _Call) -> None:
        """A plain call seated on a machine another call is still starting (``_busy_seat``) waits here until the
        machine is up, is gone, or is its own to make. Cancelled meanwhile, it goes no further: it would take a unit or
        another machine and stay listed on this one, which could then be handed to it after its end. 14 Nov 2026: of
        twelve separate calls sent at once, those that arrived while the first machines started were refused and came
        back 30 s later."""
        if rec.parent is not None or rec.machine is None:
            return
        async with self._room:
            while not rec.cancel_requested:
                seated = self._warm.get(rec.machine) if rec.machine else None
                if seated is None or seated.sandbox_id is not None or seated.busy == rec.call_id:
                    return
                await self._room.wait()
        raise RenderRefusal("WORKER_CREATE_FAILED", "the call was cancelled while its machine started", 409)

    def _drop_failed_start(self, name: str, rec: _Call, *, worker_gone: bool) -> _Warm | None:
        """The worker a start failed on. A warm or one-use worker leaves the warm set and is returned. A shared machine
        leaves it only when the failure was the machine's (``worker_gone``: a refusal of the tier's); otherwise only
        this call leaves it, and a plain call's machine goes back to the idle hold."""
        warm = self._warm.get(name)
        if warm is None or not warm.shared:
            return self._warm.pop(name, None)
        self._remove_rider(warm, rec.call_id)
        if warm.maker == rec.call_id:
            warm.maker = None
        rec.machine = None
        if worker_gone:
            owner = self._calls.get(warm.busy) if warm.busy else None
            del self._warm[name]
            warm.busy, warm.maker = None, None
            self._clear_riders(warm)
            if owner is not None and owner.children and not owner.result.terminal:
                self._units_to_machines(owner)
            self._room_changed()   # calls seated on it while it started make or find another (``_machine_up``)
            return warm
        if rec.parent is None:
            self._leave_machine(rec, warm)
        return None

    # -- warm states (module docstring, Warm states) -------------------------------------------------------------

    def _state_for(self, rec: _Call, spec: OpSpec) -> tuple[str, str, str, dict[str, Any]] | None:
        """``(key, family, kind, params)`` for a minted call that runs on a warm state, or None."""
        return None if rec.worker_call is None else self._state_place(rec, spec)

    def _state_place(self, rec: _Call, spec: OpSpec) -> tuple[str, str, str, dict[str, Any]] | None:
        """``(key, family, kind, params)`` for a call that would run on a warm state, or None: a plain call, or an item
        of a call whose items run on states (``_keeps_states``), with ``keep_warm_s`` over 0. The key is the tenant,
        the scope (the call's ``tag`` when it names none), the session family, the image, the class and, for a scene,
        every input's name and sha256 but its script's: never a link, so a re-signed input still finds its state, and
        calls with different scripts on one scene share it (each script is delivered with its call, ``_start_on_state``)."""
        call = rec.call
        if (rec.side or spec.warm is None or spec.tier != "aca" or call.session_id or rec.children or call.hold_s
                or call.keep_warm_s <= 0 or (rec.parent is not None and not self._on_states(rec))):
            return None
        family = next(((name, row["kind"]) for name, row in SESSION_FAMILIES.items()
                       if row["kind"] != "world" and row["ops"].get("cpu") == spec.name), None)
        params = spec.warm(call.params) if family is not None else None
        if params is None:
            return None
        name, kind = family
        if kind == "scene":   # the session loads the first .blend it lists: it must be the one the call renders
            blends = [i.name for i in call.inputs if i.name.endswith(".blend")]
            if not blends or blends[0] != call.params.get("blend"):
                return None
        key_doc: dict[str, Any] = {
            "tenant": rec.tenant, "scope": call.scope or call.tag, "family": name, "image": self._image(call, spec),
            "class": spec.cls, "inputs": sorted([i.name, i.sha256] for i in call.inputs
                                                if i.name != call.params.get("script")) if kind == "scene" else []}
        if call.max_gpu is not None:
            key_doc["max_gpu"] = call.max_gpu
        if call.provisioning == "spot":
            key_doc["provisioning"] = "spot"
        key = "st_" + canonical_sha256(key_doc)[:32]
        return key, name, kind, params

    def _take_state(self, rec: _Call, key: str) -> _Warm | None:
        """A state of this key with the call's whole wall left before its end, now busy with the call: for an item, one
        its own call parked between items first; else an idle one inside its keep."""
        now = self.clock()
        fits = [w for w in self._warm.values() if w.state_key == key and w.tenant == rec.tenant and w.handle
                and (w.deadline or 0) - now >= rec.call.wall_s + LINK_MARGIN_S]
        for warm in fits:
            if rec.parent is not None and warm.busy == rec.parent:
                warm.busy = rec.call_id
                return warm
        for warm in fits:
            if warm.busy is None and warm.idle_since is not None and not warm.stale(now):
                warm.end_idle(now)
                warm.busy = rec.call_id
                return warm
        return None

    def _parked(self, rec: _Call) -> list[_Warm]:
        """The states a call with items holds between its items (module docstring, Warm states), oldest first."""
        return [w for w in self._warm.values() if w.state_key and w.busy == rec.call_id and rec.children]

    def _items_to_place(self, rec: _Call) -> int:
        """How many of a call's items still wait to start and have taken no state: those a parked state is for."""
        taking = {w.busy for w in self._warm.values() if w.state_key and w.busy}
        return sum(1 for c in (self._calls.get(i) for i in rec.children)
                   if c is not None and c.result.state == "queued" and c.handle is None
                   and not c.side and c.call_id not in taking)

    def _parks(self, rec: _Call) -> bool:
        """Whether a state its item just left stays with this call: the call is open and more of its items wait than
        it parks states already, so no parked state is left with no item to take it."""
        return (not rec.result.terminal and not rec.cancel_requested
                and len(self._parked(rec)) < self._items_to_place(rec))

    def _rest_spare_parked(self, rec: _Call) -> None:
        """The parked states no waiting item of the call will take go idle for their keep, oldest first, so none stays
        held from every other caller of its scene until the whole call settles."""
        parked = self._parked(rec)
        for warm in parked[:max(0, len(parked) - self._items_to_place(rec))]:
            self._rest_state(warm)

    def _trim_parked(self, rec: _Call) -> None:
        """A call's parked states and its items running now never outnumber the units it holds: one more is deleted
        each time a unit goes back to the line, or an item needs the box (a state of another key, or a worker of
        its own)."""
        parked = self._parked(rec)
        while parked and len(parked) + rec.on_units > rec.units:
            self._forget_state(parked.pop(0))

    def _unpark(self, rec: _Call) -> None:
        """A call with items settled: the states it held between items go idle for their keep."""
        for warm in self._parked(rec):
            self._rest_state(warm)

    def _rest_state(self, warm: _Warm) -> None:
        now = self.clock()
        warm.busy, warm.idle_since = None, now
        self._schedule_expire(warm, now)

    async def _start_on_state(self, rec: _Call, spec: OpSpec, tier: Any) -> bool:
        """The call delivered to a warm state: True once it is; False for a call that runs on a worker of its own
        (its op keeps no state, or no state would open, which ``warm.fallback`` names)."""
        placed = self._state_for(rec, spec)
        parent = self._calls.get(rec.parent) if rec.parent is not None else None
        if placed is None:
            if parent is not None:
                self._trim_parked(parent)   # this item's own worker needs the box a parked state holds
            if self._keeps_off(rec):
                rec.result = _replace(rec.result, warm=self._off_warm())
            return False
        key, family, kind, params = placed
        doc: dict[str, Any] = {"key": key, "reused": False, "load_s": None, "saved_s": None, "expires_at": None,
                               "keep_warm_s": rec.call.keep_warm_s}
        reuse = True
        while True:
            warm = self._take_state(rec, key) if reuse else None
            if warm is None and parent is not None:
                self._trim_parked(parent)   # a new state needs the box a parked state of another key holds
            if warm is not None:
                ready = await self._session_state(tier, TierHandle.from_json(warm.handle))
                if (ready or {}).get("state") != "ready":   # lost, ended or silent: deleted, never reused
                    self._forget_state(warm)
                    if _ended_cleanly(ready):
                        continue   # idle, or recycled after scripts: not a loss; another or a new one
                    doc["fallback"], reuse = "STATE_LOST", False
                    continue
                warm.scripts = bool(((ready or {}).get("versions") or {}).get("scripts"))
                doc.update(reused=True, saved_s=warm.load_s)
            else:
                try:
                    warm = await self._open_state(rec, spec, tier, key, family, kind)
                except RenderRefusal as refusal:
                    if rec.cancel_requested or isinstance(refusal, CreateRefused):
                        raise   # Azure has no room: a worker of its own would be refused too; back to the line
                    rec.result = _replace(rec.result, warm={**doc, "fallback": refusal.code})
                    return False
                doc["load_s"] = warm.load_s
            if params.get("script") and not warm.scripts:   # its image's server refuses inputs: a worker of its own
                self._rest_state(warm)
                rec.result = _replace(rec.result, warm={**doc, "fallback": "SCRIPT_NOT_IN_IMAGE"})
                return False
            session = TierHandle.from_json(warm.handle)
            worker_call = {**dict(rec.worker_call or {}), "session_id": warm.state_id, "params": params}
            if kind == "scene":   # the scene is loaded: the call names only its script, if any, which the state runs
                script = params.get("script")
                worker_call["inputs"] = [i for i in worker_call.get("inputs") or () if script and i.get("name") == script]
            try:
                handle = await tier.submit_session_call(session, worker_call)
            except RenderRefusal as refusal:
                self._forget_state(warm)
                if not doc["reused"]:
                    rec.result = _replace(rec.result, warm={**doc, "fallback": refusal.code})
                    return False
                doc.update(reused=False, saved_s=None, fallback=refusal.code)
                reuse = False
                continue
            break
        handle.data["state"] = key
        if not doc["reused"]:   # the call that opened the state paid its open and load: they are its work
            handle.dispatched_at, handle.started_at = session.dispatched_at, session.started_at
        warm.calls += 1
        rec.handle = handle
        rec.result = _replace(rec.result, warm=doc)
        if parent is not None:   # whichever state it took, the call's parked states and running items fit its units
            self._rest_spare_parked(parent)
            self._trim_parked(parent)
        return True

    async def _open_state(self, rec: _Call, spec: OpSpec, tier: Any, key: str, family: str, kind: str) -> _Warm:
        """A new state, taken by the call: a session worker the engine holds, opened on the call's inputs (a scene) or
        none (models), and loaded. A state that fails to open or load is deleted, and the refusal names why."""
        tenant, now = self._tenant(rec.tenant), self.clock()
        state_id = _new_id("st_", tenant.name, key, f"{now}:{rec.call_id}")
        image_id, hosts, scope = self._image(rec.call, spec), self._hosts(tenant, spec), rec.call.scope or rec.call.tag
        worker = dc_replace(tier.session_spec(spec, state_id, tenant=tenant.name, tag=scope, image_id=image_id, hosts=hosts),
                            slot=Slot(id=state_id, index=1, memory_gib=self._host_budget(tier, spec.cls)))
        state_labels: dict[str, str] = {}
        if rec.call.priority == TRAINING or rec.call.provisioning == "spot":
            state_labels["provisioning"] = "spot"
        if rec.call.max_gpu == "l4":
            state_labels["max_gpu"] = "l4"
        if state_labels:
            worker = dc_replace(worker, labels={**worker.labels, **state_labels})
        script = rec.call.params.get("script")   # a script comes with each call, never loaded with the scene
        inputs = tuple(i for i in (rec.worker_call or {}).get("inputs") or ()
                       if i.get("name") != script) if kind == "scene" else ()
        doc = WorkerSession(session_id=state_id, op_family=family, op=spec.name, compute="cpu", inputs=inputs,
                            idle_s=STATE_SERVER_IDLE_S, max_s=STATE_MAX_S, deadline_unix=int(now + STATE_MAX_S),
                            created_at=now, egress_expected=egress_triple(hosts) if tier.egress_wall else None)
        warm = _Warm(name=worker.name, tenant=tenant.name, image_id=image_id, cls=spec.cls, sandbox_id=None, handle={},
                     tier=spec.tier, busy=rec.call_id, tag=scope, state_key=key, state_id=state_id,
                     deadline=now + STATE_MAX_S, busy_core_s=None, **self._made_as(spec),
                     provisioning=state_labels.get("provisioning"), max_gpu=rec.call.max_gpu)
        self._warm[warm.name] = warm
        self._trim_for_create()
        try:
            await self._trimmed()
            session = await tier.open_session(worker, doc.to_json(), state_id)
            warm.sandbox_id, warm.handle = session.ref, session.to_json()
            while True:
                state = await self._session_state(tier, session) or {}
                if state.get("state") == "ready":
                    load = state.get("load_s")
                    warm.load_s = round(float(load), 3) if isinstance(load, (int, float)) and not isinstance(load, bool) else None
                    warm.scripts = bool((state.get("versions") or {}).get("scripts"))
                    return warm
                if state.get("state") in ("failed", "ended", "lost"):
                    error = state.get("error") or {}
                    raise RenderRefusal(str(error.get("code") or "SESSION_LOAD_FAILED"),
                                        str(error.get("message") or f"the state's worker {state['state']} before it loaded"), 502)
                if rec.cancel_requested:
                    raise RenderRefusal("SESSION_CLOSED", "the call was cancelled while its state loaded", 409)
                if self.clock() - now >= SESSION_LOAD_S + int(tier.lead_s):
                    raise RenderRefusal("SESSION_LOAD_FAILED", f"no load in {SESSION_LOAD_S} s", 502)
                await self._pause(rec, min(self.poll_interval_s, STATE_LOAD_POLL_S))
        except BaseException:
            self._forget_state(warm)
            raise

    def _forget_state(self, warm: _Warm) -> None:
        """The state leaves the warm set now and its worker is deleted (with its ledger row)."""
        if self._warm.get(warm.name) is warm:
            del self._warm[warm.name]
        warm.end_idle(self.clock())
        warm.busy = None
        if warm.handle:
            self._spawn_free(self._delete_warm(warm))
        else:
            self._record_state(warm)

    def _settle_state(self, rec: _Call, handle: TierHandle) -> None:
        """The state's call settled: the state is kept until the latest of its keep and this call's ``keep_warm_s``
        from now, parked with the item's call while that call has items waiting, else idle; or deleted when the call
        did not succeed or its worker is gone (a state that failed or may have changed is never reused). A state the
        engine no longer tracks (a restart) has its worker deleted."""
        warm, doc = self._warm.get(handle.worker), dict(rec.result.warm or {})
        if warm is None or warm.busy != rec.call_id:
            tier = self._tier_of(handle)
            if warm is None and handle.deleted_at is None and tier is not None:
                self._spawn_free(tier.delete(handle))
            rec.result = _replace(rec.result, warm={**doc, "expires_at": None})
            return
        if handle.deleted_at is not None or rec.result.state != "succeeded":
            self._forget_state(warm)
            rec.result = _replace(rec.result, warm={**doc, "expires_at": None})
            return
        now = self.clock()
        warm.expires = max(warm.expires or 0.0, now + rec.call.keep_warm_s)
        rec.result = _replace(rec.result, warm={**doc, "expires_at": iso(warm.expires)})
        parent = self._calls.get(rec.parent) if rec.parent is not None else None
        if parent is not None and self._parks(parent):
            warm.busy = parent.call_id   # parked: the call's next item takes it, and no other call can
            return
        self._rest_state(warm)

    async def _expire_idle(self, warm: _Warm, since: float) -> None:
        """A state is deleted at its ``expires`` and an idle machine right at its ``ends_at()`` deadline, unless
        a call took it since. A state kept past ``STATE_HEARTBEAT_S`` is read that often meanwhile, which keeps its
        sandbox from suspending; one that answers failed, ended or lost is deleted then. A read that goes unanswered
        (``session_state`` None) or raises is tried again at the next beat: one missed exec never throws a keep away,
        and the state still ends at its ``expires``."""
        beat = since
        try:
            while True:
                end = warm.ends_at()
                if end is None:
                    return
                wake = min(end, beat + STATE_HEARTBEAT_S) if warm.state_key else end
                await asyncio.sleep(max(0.0, wake - self.clock()))
                if warm.busy is not None or warm.idle_since != since or self._warm.get(warm.name) is not warm:
                    return
                if wake >= end:
                    latest_end = warm.ends_at()
                    if latest_end is None:
                        return
                    if latest_end > wake:
                        continue   # deadline extended while asleep (e.g. state keep refreshed)
                    await self._drop_warm(warm)
                    return
                try:
                    ready = await self._session_state(self.tiers[warm.tier], TierHandle.from_json(warm.handle))
                except Exception:   # noqa: BLE001 - an unread beat is a missed beat, never the end of this loop
                    ready = None
                if warm.busy is not None or warm.idle_since != since or self._warm.get(warm.name) is not warm:
                    return   # a call took it during the read; that call's own read decides
                if ready is not None and ready.get("state") in ("failed", "ended", "lost"):
                    if self._claim_drop(warm):
                        await self._delete_warm(warm)
                    return
                beat = self.clock()
        finally:
            try:
                cur = asyncio.current_task()
            except RuntimeError:
                cur = None
            if cur is not None and warm.expire_task is cur:
                warm.expire_task = None

    def _pick_worker(self, rec: _Call, spec: OpSpec, *, reuse: bool = True, prefer_vm: bool = True) -> tuple[str, str | None]:
        """A one-use op's own worker; a ``tree`` op's idle warm worker of the same tenant and tag (the run: a box that
        held one run's files is never handed to another) holding at least half its input bytes, or a new warm worker
        (always, with ``reuse`` false). The chosen warm worker is busy until the call settles. A shared op's call runs on
        the machine it was seated on (a plain one at its submit: an idle machine it claimed, else ``_busy_seat``); a plain one not seated takes an idle
        machine of its tenant and scope or makes its own, and so does an item whose machine would not start it (module
        docstring, Machines)."""
        if self._shares(rec):
            seated = self._warm.get(rec.machine) if rec.machine else None
            if seated is not None and seated.sandbox_id is not None:
                return seated.name, seated.sandbox_id
            if seated is not None and seated.sandbox_id is None and seated.maker == rec.call_id:
                return seated.name, None
            if rec.parent is not None and rec.parent in self._calls:
                parent = self._calls[rec.parent]
                existing = self._free_seat(parent, rec, spec)
                if existing is not None and existing.sandbox_id is not None:
                    self._add_rider(existing, rec, spec)
                    rec.machine = existing.name
                    rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
                    self._record(rec)
                    return existing.name, existing.sandbox_id
            if (reuse and rec.parent is None
                    and self._idle_machine(rec.tenant, rec.call, spec, rec=rec, prefer_vm=prefer_vm) is None
                    and self._packs(spec)):
                seat = self._busy_seat(rec.tenant, rec.call, spec)
                if seat is not None and seat.sandbox_id is not None:
                    self._ride(seat, rec, spec)
                    return seat.name, seat.sandbox_id
            if rec.parent is None and not rec.units:
                self._take_unit(rec, spec)   # it rode a busy machine that is gone: any other machine needs a unit
            idle = (
                self._take_idle_machine(rec, spec, owner=rec.call_id, prefer_vm=prefer_vm)
                if reuse and rec.parent is None
                else None
            )
            if idle is not None:
                self._add_rider(idle, rec, spec)
                rec.machine = idle.name
                rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
                self._record(rec)   # a restart re-sends the call to this machine, never to another
                return idle.name, idle.sandbox_id
            warm = self._machine(rec, spec, self._attempt_worker(rec, spec), owner=rec.parent or rec.call_id)
            self._add_rider(warm, rec, spec)
            rec.machine = warm.name
            return warm.name, None
        if spec.one_use:
            self._trim_for_create()
            return self._attempt_worker(rec, spec), None
        image_id = self._image(rec.call, spec)
        for warm in self._warm.values():
            if (reuse and warm.prepared and warm.busy is None and warm.state_key is None and warm.tenant == rec.tenant
                    and warm.tag == rec.call.tag
                    and warm.image_id == image_id and warm.cls == spec.cls and warm.runs(spec)
                    and warm.matches_policy(rec.call)):
                # made for this call while its caller minted the links: taken even while its create is in flight
                warm.prepared, warm.busy, warm.idle_since = False, rec.call_id, None
                rec.result = _replace(rec.result, worker={**rec.result.worker, "prepared": True})
                return warm.name, warm.sandbox_id
        wanted = {i.name: (i.sha256, i.bytes) for i in rec.call.inputs}
        total = sum(max(1, b) for _, b in wanted.values())
        image_id, best, best_bytes, now = self._image(rec.call, spec), None, 0, self.clock()
        for warm in self._warm.values():
            if (not reuse or warm.busy is not None or warm.state_key is not None or warm.tenant != rec.tenant
                    or warm.tag != rec.call.tag
                    or warm.image_id != image_id or warm.cls != spec.cls or not warm.runs(spec)
                    or not warm.matches_policy(rec.call) or warm.sandbox_id is None
                    or (warm.idle_since is not None and now - warm.idle_since > WARM_TTL_S)):
                continue
            overlap = sum(max(1, b) for name, (sha, b) in wanted.items() if (warm.held.get(name) or ("",))[0] == sha)
            if overlap > best_bytes:
                best, best_bytes = warm, overlap
        if best is not None and 2 * best_bytes >= total:
            best.busy, best.idle_since = rec.call_id, None
            rec.result = _replace(rec.result, worker={**rec.result.worker, "reused": True})
            return best.name, best.sandbox_id
        name = self._attempt_worker(rec, spec)
        self._warm[name] = _Warm(name=name, tenant=rec.tenant, image_id=image_id, cls=spec.cls, sandbox_id=None,
                                 handle={}, busy=rec.call_id, tag=rec.call.tag, tier=spec.tier,
                                 **self._made_as(spec))
        # only a new box can pass ``C``: the trim runs now, never for a call that takes an idle worker (it adds none)
        self._trim_for_create()
        return name, None

    async def _outgrew_berth(self, rec: _Call) -> bool:
        """Whether an attempt ran out of memory beside others on a big VM, early enough to run again alone."""
        placed = rec.handle.data.get("placed") or {}
        if not placed.get("berth") or placed.get("berth_alone") or rec.cancel_requested:
            return False
        if self.clock() - (rec.dispatched_at or self.clock()) > RERUN_ALONE * float(rec.call.wall_s or math.inf):
            return False
        doc = await self._result_doc(rec)
        if not isinstance(doc, Mapping) or not (doc.get("error") or doc.get("exit_code")):
            return False
        # a script whose child was killed for memory often ends by its own exit code: the kernel's count says it all the same
        return (doc.get("error") or {}).get("code") == "OP_OUT_OF_MEMORY" or int(doc.get("oom_kills") or 0) > 0

    @staticmethod
    def _cut_short(rec: _Call, error: Mapping[str, Any] | None, meters: Mapping[str, Any]) -> bool:
        """Whether a call beside others failed for what they took and not for what it asked: its time limit ended it though, without the
        seconds they cost it, it had not had its own limit yet; or it ran out of memory below what it would have had alone. Its caller
        does not pay for that (``meters.cut_short``)."""
        placed = (rec.handle.data.get("placed") or {}) if rec.handle is not None else {}
        if not error or not placed.get("berth") or placed.get("berth_alone"):
            return False
        if error.get("code") == "WALL_EXCEEDED":
            lost, ran = float(meters.get("lost_s") or 0), meters.get("running_s")
            return lost > 0 and ran is not None and float(ran) - lost < float(rec.call.wall_s or 0)
        peak = meters.get("memory_peak_gib")
        return error.get("code") == "OP_OUT_OF_MEMORY" and peak is not None and float(peak) < ALONE_GIB

    async def _stop_attempt(self, rec: _Call, tier: Any) -> str:
        """The attempt's worker deleted. In the side pool a delete nobody confirmed never decides the call: the machine ends by its own
        life, and what it still writes goes to its own attempt's slots. What went wrong with the delete, or nothing."""
        try:
            await tier.cancel(rec.handle)
        except Exception as error:  # noqa: BLE001 - the next hygiene pass asks again
            if not rec.side:
                raise
            return f"; its machine's delete was not confirmed ({type(error).__name__})"
        return ""

    async def _poll_loop(self, rec: _Call, tier: Any, *, retry_lost: bool = False) -> str:
        """``exited`` when the tier reports the attempt done; ``preempted`` for the next attempt, ``lost`` for it too
        when ``retry_lost`` (a lost worker that left no result, its worker cancelled), and ``reclaimed`` when the
        provider took the machine back and the call may be taken over (``_takes_over``); the other ends (lost on the
        last attempt, a reclaim with no attempt left, failed, the wall, a cancel) settle here."""
        handle = rec.handle
        if retry_lost:
            handle.data["reruns"] = True   # a tier may call a new machine lost sooner (``aca.NEVER_ANSWERED_S``)
        while True:
            if rec.cancel_requested:
                await self._stop_attempt(rec, tier)
                await self._settle(rec, "cancelled", None)
                return "settled"
            started = self.clock()
            state = await self._poll_once(rec, tier, handle)
            if state is None:   # a cancel arrived during a long poll: the loop's top deletes the worker now
                continue
            if state.kind == "exited":
                if retry_lost and await self._outgrew_berth(rec):
                    await self._stop_attempt(rec, tier)
                    self._note_attempt(rec, "too_small")   # we put it beside others: alone next, and one bill
                    return "lost"
                return "exited"
            if state.kind == "lost":
                if rec.grants and await self._result_doc(rec) is not None:
                    return "exited"   # the worker left its result before it went silent: that is its outcome
                await self._stop_attempt(rec, tier)
                if retry_lost and not rec.cancel_requested:
                    self._note_attempt(rec, "lost")
                    return "lost"
                if rec.side and rec.cancel_requested:
                    await self._settle(rec, "cancelled", None)
                    return "settled"
                await self._settle(rec, "failed", {"code": "WORKER_LOST", "message": "the worker answered no poll"})
                return "settled"
            if state.kind == "reclaimed":   # module docstring, Takeover
                if rec.grants and await self._result_doc(rec) is not None:
                    return "exited"   # the worker left its result before its machine was taken: that is its outcome
                await self._stop_attempt(rec, tier)
                self._note_attempt(rec, "reclaimed", state.error)
                if self._takes_over(rec):
                    return "reclaimed"
                why = ("it was cancelled" if rec.cancel_requested else
                       "a call with its own slots or in a session has one attempt"
                       if rec.call.slots is not None or rec.call.session_id else
                       f"it had its {RECLAIM_ATTEMPTS} attempts")
                await self._settle(rec, "failed", {"code": "WORKER_LOST", "message": (
                    f"the provider took the attempt's machine back ({state.error}) and the call was not run again: "
                    f"{why}")})
                return "settled"
            if state.kind == "failed":
                if retry_lost and rec.side:
                    await self._leave_side(rec, tier, str(state.error))
                    return "lost"
                await self._stop_attempt(rec, tier)
                await self._settle(rec, "failed", {"code": state.error,
                                                   "message": f"the {tier.name} tier failed the attempt"})
                return "settled"
            if state.kind == "preempted":
                await self._stop_attempt(rec, tier)
                if rec.call.slots is not None:
                    await self._settle(rec, "failed", {"code": "GPU_PREEMPTED", "message": "the attempt was "
                                                       "preempted; a call with its own slots has one attempt"})
                    return "settled"
                return "preempted"
            deadline = rec.wall_deadline
            if deadline is not None and self.clock() >= deadline + WALL_GRACE_S:
                if rec.grants and await self._result_doc(rec) is not None:
                    return "exited"   # it finished and no poll said so: its result is its outcome
                if retry_lost and rec.side:
                    await self._leave_side(rec, tier, "WALL_EXCEEDED")
                    return "lost"
                await self._stop_attempt(rec, tier)
                await self._settle(rec, "failed", {"code": "WALL_EXCEEDED", "message": f"no exit {WALL_GRACE_S} s after the wall"})
                return "settled"
            await self._pause(rec, self.poll_interval_s - (self.clock() - started))

    async def _poll_once(self, rec: _Call, tier: Any, handle: TierHandle) -> Any:
        """One poll of the tier, or ``None`` when a cancel arrived before it answered: a long poll holds its exec up to
        25 s, and a cancel is acted on at once (K11). A poll that does not answer never holds the loop: after
        ``poll_answer_s``, or at the call's wall and its grace when that comes first, it reads as ``running``, so the
        loop checks the wall and asks again, and the new poll finds a machine that is gone. The abandoned poll ends on
        its own and changes nothing on the handle once the worker is deleted (``tiers/aca.py``)."""
        loop, limit, deadline = asyncio.get_running_loop(), self.poll_answer_s, rec.wall_deadline
        if deadline is not None:
            limit = min(limit, max(POLL_LEAST_S, deadline + WALL_GRACE_S - self.clock()))
        ends = loop.time() + limit
        poll = asyncio.ensure_future(tier.poll(handle))
        while not poll.done():
            woken = asyncio.ensure_future(rec.wake.wait())
            await asyncio.wait({poll, woken}, timeout=max(0.0, ends - loop.time()), return_when=asyncio.FIRST_COMPLETED)
            woken.cancel()
            if poll.done():
                break
            rec.wake.clear()
            if rec.cancel_requested or loop.time() >= ends:
                poll.add_done_callback(lambda done: done.cancelled() or done.exception())
                return None if rec.cancel_requested else TierState.running()
        return poll.result()

    async def _session_state(self, tier: Any, handle: TierHandle) -> dict[str, Any] | None:
        """The tier's ``session_state``, or None (a read that went unanswered) after ``poll_answer_s``, so a read that
        never comes back holds neither a session's loop nor a state's."""
        read = asyncio.ensure_future(tier.session_state(handle))
        try:
            done, _ = await asyncio.wait({read}, timeout=self.poll_answer_s)
        except asyncio.CancelledError:
            read.cancel()
            raise
        if done:
            return read.result()
        read.add_done_callback(lambda late: late.cancelled() or late.exception())
        return None

    async def _collect(self, rec: _Call, spec: OpSpec, tier: Any) -> None:
        """Read ``result.json`` from staging, list the outputs (a staging output with its read link, a caller's slot
        by its id, an output equal to an input by ``ref``), then settle."""
        worker_call = WorkerCall.from_json(rec.worker_call)
        deadline = (rec.wall_deadline or self.clock()) + RESULT_GRACE_S
        doc = None
        while doc is None:
            doc = await self._result_doc(rec)
            if doc is None:
                if rec.cancel_requested:
                    if rec.handle is not None:
                        await tier.cancel(rec.handle)
                    await self._settle(rec, "cancelled", None)
                    return
                if self.clock() >= deadline:
                    if rec.handle is not None:   # an item of a GPU job holds none: its job is the call's
                        await tier.cancel(rec.handle)
                    await self._settle(rec, "failed", {"code": "UNKNOWN_OUTCOME", "message": "the worker exited and left no readable result"})
                    return
                await self._pause(rec, self.poll_interval_s)
        try:
            parsed = WorkerResult.parse(doc, worker_call)
        except RenderRefusal as refusal:
            if refusal.code == "UNKNOWN_OUTCOME" and rec.handle is not None:
                await tier.cancel(rec.handle)
            await self._settle(rec, "failed", refusal.doc())
            return
        outputs, blobs = [], {}
        for out in parsed.outputs:
            row = {"path": out["path"], "sha256": out["sha256"], "bytes": int(out["size_bytes"]),
                   "media_type": out["media_type"]}
            if "ref" in out:
                row["ref"] = out["ref"]
            else:
                grant = rec.grants["slots"][out["slot"]]
                if grant["id"] is not None:
                    row["slot"] = grant["id"]
                else:
                    blobs[out["path"]] = grant["blob"]   # its read link is signed on view
            outputs.append(row)
        rec.grants["output_blobs"] = blobs
        error: dict | None = None
        tail = output_tail(parsed.stderr_tail)
        count = sum(map(finished_file, outputs))
        finished = f"; kept {count} file{'s' * (count > 1)} from {KEEP_DIR[:-1]}" if count else ""
        if parsed.error is not None:
            said = str(parsed.error.get("message") or "").strip()[:400] or f"{rec.call.op} stopped {parsed.error['code']}"
            said += finished
            error = {"code": parsed.error["code"], "message": f"{said}; its output ended: {tail}" if tail else said}
            if isinstance(parsed.error.get("input"), str):
                error["input"] = parsed.error["input"]
            if error["code"] == "INPUT_HASH_MISMATCH" and error.get("input") in rec.grants.get("staged", {}):
                await self.staging.drop(rec.grants["staged"][error["input"]])   # a bad upload never poisons the name
        elif parsed.exit_code != 0:
            said = f"{rec.call.op} exited {parsed.exit_code}{finished}"
            error = {"code": "OP_FAILED", "message": f"{said}; its output ended: {tail}" if tail else
                     f"{said} and printed nothing"}
        rec.result = _replace(rec.result, outputs=tuple(outputs), ignored=tuple(parsed.ignored),
                              exit_code=parsed.exit_code, log_path=worker_call.log_path,
                              nonce_echoed=parsed.nonce_echoed(worker_call),
                              code_sha256=parsed.code_sha256 or rec.result.code_sha256,
                              **({"exec_error": parsed.exec_error} if parsed.exec_error else {}),
                              **({"run_record": parsed.run_record} if parsed.run_record else {}))
        ledger_grants = ({k: v for k, v in rec.grants.items() if k not in ("held", "held_version")}
                         if self._is_world_session(rec.call.session_id) else rec.grants)
        self.ledger.append({**self._call_row(rec), "grants": ledger_grants})   # the worker call is on its mint row
        if rec.call.session_id and rec.parent is None and self._is_world_session(rec.call.session_id):
            if error is None:
                world = await self._world_work_saved(rec)
                if world is not None:
                    rec.result = _replace(rec.result, world=world)
            else:
                (rec.grants or {}).pop("held", None)
                (rec.grants or {}).pop("held_version", None)
        elif error is None and rec.call.session_id and rec.parent is None and SCENE_ACTIONS & set(rec.call.params):
            world = await self._world_saved(rec)   # a writing session's exec or save commits before it settles
            if world is not None:
                rec.result = _replace(rec.result, world=world)
        elif error is None and rec.call.session_id and rec.parent is None:
            world = self._world_rendered(rec)   # a writer's render drew the head's files, brought first
            if world is not None:
                rec.result = _replace(rec.result, world=world)
        await self._settle(rec, "failed" if error else "succeeded", error, parsed=parsed)

    async def _settle(self, rec: _Call, state: str, error: dict | None, *, parsed: WorkerResult | None = None,
                      cancel_error: str | None = None) -> None:
        """The one place a call becomes terminal: the tier's retention rule, meters, the warm set, the ledger row, and
        its units freed (a GPU slot frees when the attempt's pool is gone)."""
        if rec.result.terminal:
            return
        rec.lined = False   # however it ends, a settled call is out of the line
        self._held_until_now(rec)
        self._open.pop(rec.call_id, None)
        if state == "failed":
            error = failure_with_reason(rec.call.op, error)
        tier, handle = self._tier(rec), rec.handle
        finished = unix_of(parsed.finished_at) if parsed is not None else None
        finished = finished if finished is not None else self.clock()
        meters: dict[str, Any] = dict(rec.result.meters)
        worker: dict[str, Any] = dict(rec.result.worker)
        egress: dict[str, Any] = dict(rec.result.egress)
        if cancel_error is not None:
            worker["cancel_error"] = cancel_error
        if handle is not None:
            if parsed is not None:
                handle.finished_at = finished
            was_deleted = handle.deleted_at is not None
            try:
                await self._in_time(tier.settle(handle))
            except Exception as settle_error:  # noqa: BLE001 - retention is recorded, never a second failure
                worker["settle_error"] = f"{type(settle_error).__name__}: {str(settle_error)[:200]}"
            if handle.deleted_at is not None and not was_deleted and parsed is not None:
                handle.deleted_at = finished
            if handle.held_until is not None and parsed is not None:
                handle.held_until = finished + handle.hold_s
            try:
                meters = (await self._in_time(tier.meters(handle))).to_json()
            except Exception:  # noqa: BLE001
                meters = {"tier": handle.tier, "sku": handle.cls, "wall_s": None, "running_s": None}
            if parsed is not None:
                meters.update(transfer_in_bytes=parsed.transfer_in_bytes, transfer_out_bytes=parsed.transfer_out_bytes,
                              cpu_s=parsed.cpu_s)
            if not rec.call.session_id:
                meters.update({key: handle.data[key] for key in ("memory_peak_gib", "cores_peak", "lost_s") if handle.data.get(key) is not None})
                if meters.get("memory_peak_gib") is not None:
                    meters["peak_memory_gb"] = round(float(meters["memory_peak_gib"]) * 2**30 / 1_000_000_000, 4)
                if meters.get("lost_s") and meters.get("wall_s"):   # its wall, had it been alone on the machine
                    meters["alone_s"] = round(max(0.0, float(meters["wall_s"]) - float(meters["lost_s"])), 3)
                if self._cut_short(rec, error, meters):
                    meters["cut_short"] = True
            for key, value in ((rec.grants or {}).get("earlier") or {}).items() if rec.children else ():
                if meters.get(key) is not None:   # a GPU call's earlier jobs (``_gpu_job_submit``)
                    meters[key] = round(float(meters[key]) + float(value), 3)
            worker.update({"kind": handle.tier, "name": handle.worker, "sandbox_id": handle.ref,
                           "image_id": handle.image_id, "class": handle.cls, "attempt": handle.attempt,
                           "created_at": iso(handle.created_at), "deleted_at": iso(handle.deleted_at),
                           "held_until": iso(handle.held_until)})
            if parsed is not None:
                worker.update(lscpu=parsed.lscpu, image=parsed.image, phases=worker_phases(parsed))
                if parsed.notes:   # how the op ran, as it said (the timeline, the video encoder); never an output
                    worker["notes"] = dict(parsed.notes)
            egress = dict(handle.egress) if handle.egress else egress
        elif rec.children:
            meters = self._items_meters(rec)
        warm_doc = (self._items_warm(rec) if rec.children and self._on_states(rec) else
                    self._off_warm() if rec.children and self._keeps_off(rec) else rec.result.warm)
        record = run_record.placed(rec.result.run_record, handle.data.get("placed") if handle is not None else None)
        rec.result = _replace(rec.result, state=state, error=error, worker=worker, egress=egress, meters=meters,
                              finished_at=iso(finished), warm=warm_doc, run_record=record)
        rec.result = _replace(rec.result, meters=self._job_meters(rec, finished))
        # The terminal state is set: whatever the ledger does next, the parent's rows, the session's busy flag and the
        # call's units follow it (a failed write must never leave capacity held by a call that is over, K3).
        try:
            self._note_script(rec)
            self._settle_warm(rec, parsed)
            self.ledger.append_many([row for row in (self._worker_row(rec), self._job_row(rec), self._call_row(rec))
                                     if row is not None])   # one fsync for the settle
        finally:
            if rec.parent is not None:
                parent = self._calls.get(rec.parent)
                if parent is not None and not parent.result.terminal:
                    parent.result = _replace(parent.result, items=self._item_rows(parent))
            try:
                if rec.call.session_id:
                    await self._session_call_settled(rec)
            finally:
                if rec.holder:
                    if rec.gpu and handle is not None:
                        self._spawn_free(self._release_gpu(rec, tier))
                    else:
                        self._free(rec.call_id)
                        self._spawn_free(self._trim_warm())
                rec.done.set()

    def _keeps_off(self, rec: _Call) -> bool:
        """A call of a warm row on ACA, outside a session, whose caller set ``keep_warm_s`` 0."""
        spec = self.ops[rec.call.op]
        return spec.warm is not None and spec.tier == "aca" and not rec.call.session_id and rec.call.keep_warm_s == 0

    @staticmethod
    def _off_warm() -> dict[str, Any]:
        """``warm`` of a call whose caller set ``keep_warm_s`` 0: no state was made or used."""
        return {"key": None, "reused": False, "load_s": None, "saved_s": None, "expires_at": None, "keep_warm_s": 0}

    def _items_warm(self, rec: _Call) -> dict[str, Any]:
        """A call with items on warm states (module docstring, Warm states): its ``warm`` summed over its items, whose
        own records keep each one's."""
        docs = [d for d in (self._calls[c].result.warm for c in rec.children if c in self._calls) if d]
        on = [d for d in docs if d.get("key")]
        opened = [d for d in on if not d.get("reused") and d.get("load_s") is not None]   # each opened a state and loaded
        ends = [d["expires_at"] for d in on if d.get("expires_at")]
        fallbacks = [d["fallback"] for d in docs if d.get("fallback")]
        return {"key": on[0]["key"] if on else None, "keep_warm_s": rec.call.keep_warm_s, "items": len(rec.children),
                "loads": len(opened), "reused": sum(1 for d in on if d.get("reused")),
                "load_s": round(sum(float(d["load_s"]) for d in opened), 3),
                "saved_s": round(sum(float(d.get("saved_s") or 0) for d in on if d.get("reused")), 3),
                "expires_at": max(ends) if ends else None, **({"fallback": fallbacks[0]} if fallbacks else {})}

    def _job_meters(self, rec: _Call, finished: float) -> dict[str, Any]:
        """The settled call's meters with how its compute filled the wait (module docstring, Meters): ``op_s`` (the
        seconds its ops ran, summed over items, from the workers' own moments), ``cores`` (``cpu_s / op_s``, the cores
        it used while computing), ``machine_share`` (those cores over those of the machine it really ran on),
        ``held_cores`` (the cores of that machine set aside for it: all of them, or its seat's share) and ``core_share``
        (used over held: 1 is a call that fills what it is paid for), ``compute_s`` (the seconds at
        least one of its ops was running), ``wait_s`` (accept to settle) and ``compute_share_of_wall`` (``compute_s /
        wait_s``). Added only when a worker reported its op's moments."""
        meters = dict(rec.result.meters)
        runs = [self._calls[c] for c in [*rec.children, *([rec.joiner] if rec.joiner else [])] if c in self._calls] \
            if rec.children else [rec]
        spans, had_core_s, held_core_s = [], 0.0, 0.0
        for run in runs:
            phases = run.result.worker.get("phases") or {}
            began, ended = unix_of(phases.get("op_started_at")), unix_of(phases.get("op_finished_at"))
            if began is not None and ended is not None and ended >= began:
                spans.append((began, ended))
                had, held = self._cores_held(run)
                had_core_s, held_core_s = had_core_s + (ended - began) * had, held_core_s + (ended - began) * held
        if not spans:
            return meters
        op_s = sum(ended - began for began, ended in spans)
        compute_s, reach = 0.0, None
        for began, ended in sorted(spans):   # the union of the op spans: items side by side count once
            if reach is None or began > reach:
                compute_s, reach = compute_s + ended - began, ended
            elif ended > reach:
                compute_s, reach = compute_s + ended - reach, ended
        cpu = meters.get("cpu_s")
        cores = round(float(cpu) / op_s, 3) if cpu is not None and op_s > 0 else None
        machine, held = (had_core_s / op_s, held_core_s / op_s) if op_s > 0 else (0.0, 0.0)
        accepted = unix_of(rec.result.created_at)
        wait_s = round(max(0.0, finished - accepted), 3) if accepted is not None else None
        held = 0.0 if rec.call.session_id else held   # a session's slot holds a share the machine's meters don't name
        meters.update(op_s=round(op_s, 3), cores=cores,
                      machine_share=round(cores / machine, 4) if cores is not None and machine else None,
                      held_cores=round(held, 3) if held else None,
                      core_share=round(cores / held, 4) if cores is not None and held else None,
                      compute_s=round(compute_s, 3), wait_s=wait_s,
                      compute_share_of_wall=round(min(1.0, compute_s / wait_s), 4) if wait_s else None)
        return meters

    def _cores_held(self, run: _Call) -> tuple[float, float]:
        """The cores of the machine a call ran on, by its own meters (a big VM's 32, not the class's 16: until 25 Dec 2026
        a script that used 15.5 of 32 read as 97 % busy), and the part of them its seat sets aside. Zero where unknown."""
        spec, meters = self.ops[run.call.op], run.result.meters
        if meters.get("vcpu_s") and meters.get("running_s"):   # the tier's own word for the machine it ran on
            cores = float(meters["vcpu_s"]) / float(meters["running_s"])
        else:
            cores = float(self._tier(run).size(spec.cls).get("vcpu") or 0)
        if not cores:
            return 0.0, 0.0
        handle = getattr(run, "handle", None)
        placed = (handle.data.get("placed") or {}) if handle is not None else {}
        if placed.get("berth_cores"):
            return cores, float(placed["berth_cores"])
        seat = cpu_seat_units(spec, self._cpu_gib(spec), run.call.params) if spec.tier == "aca" and self._shares(run) else CPU_SEAT_UNITS
        return cores, cores * seat / CPU_SEAT_UNITS

    def _items_meters(self, rec: _Call) -> dict[str, Any]:
        """A call whose items ran on workers of their own (it holds no handle): each measured quantity is the sum of
        its items', and unknown (None) when any item that reached a worker left it unknown; an item that never
        reached one adds nothing (S4)."""
        ran = [self._calls[c].result.meters for c in [*rec.children, *([rec.joiner] if rec.joiner else [])]
               if c in self._calls and self._calls[c].result.worker.get("name")]
        if not ran:
            return {}
        first = ran[0]
        meters: dict[str, Any] = {"tier": first.get("tier"), "sku": first.get("sku")}
        if len({m.get("sku") for m in ran}) > 1:   # each machine is priced by its own seconds
            seconds: dict[str, Any] = {}
            for m in ran:
                had, more = seconds.get(str(m.get("sku")), 0.0), m.get("running_s")
                seconds[str(m.get("sku"))] = None if had is None or more is None else round(had + float(more), 3)
            meters["sku_s"] = seconds
        for key in ITEM_METERS:
            values = [m.get(key) for m in ran]
            if key not in first and all(v is None for v in values):
                continue
            meters[key] = None if any(v is None for v in values) else round(sum(float(v) for v in values), 3)
        if lost := sum(float(m.get("lost_s") or 0) for m in ran):   # what the items' neighbours cost them (``alone_s``)
            meters["lost_s"] = round(lost, 3)
            if meters.get("wall_s"):
                meters["alone_s"] = round(max(0.0, float(meters["wall_s"]) - lost), 3)
        for key in ("memory_peak_gib", "cores_peak"):   # one item's, the largest: items need not run at the same moment
            if peaks := [float(m[key]) for m in ran if m.get(key) is not None]:
                meters[key] = max(peaks)
        return meters

    async def _release_gpu(self, rec: _Call, tier: Any) -> None:
        """The GPU slot is held until the tier reports the attempt's pool gone."""
        try:
            while rec.handle is not None and not await tier.pool_gone(rec.handle):
                await self._pause(None, self.poll_interval_s)
        finally:
            self._free(rec.call_id)

    def _settle_warm(self, rec: _Call, parsed: WorkerResult | None) -> None:
        """A ``tree`` call's worker becomes idle holding the call's inputs with its outputs applied; a worker that is
        gone leaves the warm set."""
        handle = rec.handle
        self._note_work(rec)
        if rec.children:
            self._unpark(rec)   # the states its items left between them go idle for their keep
            for warm in self._call_machines(rec):   # claimed as it left the line, and it settled before its items ran
                self._release_machine(warm)
        seated = self._warm.get(rec.machine) if rec.machine and rec.parent is None else None
        if handle is None and seated is not None and seated.shared and rec.call_id in seated.riders:
            self._leave_machine(rec, seated)   # a plain call seated on a machine that settled before it started
        kept = self._warm.get(handle.worker) if handle is not None else None
        if kept is not None:
            if kept.state_key:   # its resident process outlives its calls: the machine's own total, never a sum of calls
                kept.busy_core_s = handle.data.get("machine_cpu_s", kept.busy_core_s)
            elif rec.result.meters.get("cpu_s"):
                kept.busy_core_s += float(rec.result.meters["cpu_s"])   # the kept machine's measured work (Meters)
            op_s = rec.result.meters.get("op_s")
            if op_s is None and parsed is not None:
                began, ended = unix_of(parsed.op_started_at), unix_of(parsed.op_finished_at)
                if began is not None and ended is not None and ended >= began:
                    op_s = ended - began
            if op_s is None and rec.result.meters.get("running_s") is not None:
                op_s = float(rec.result.meters["running_s"])
            if op_s is not None and float(op_s) > 0:
                kept.active_op_s += float(op_s)
        if handle is not None and handle.data.get("state"):
            self._settle_state(rec, handle)
            return
        if handle is not None and handle.data.get("shared"):
            self._settle_machine(rec, handle)
            return
        if handle is None or self.ops[rec.call.op].one_use or rec.call.session_id:
            return
        warm = self._warm.get(handle.worker)
        if warm is None:
            return
        if handle.deleted_at is not None or rec.result.state != "succeeded":
            # a worker whose call did not succeed holds a tree nobody should build on: it leaves the warm set now,
            # before any await, so no call can take it while its delete runs (K4)
            warm.busy, warm.sandbox_id, warm.handle = None, handle.ref, handle.to_json()
            self._warm.pop(warm.name, None)
            if handle.deleted_at is None:
                self._spawn_free(self._delete_warm(warm))
            return
        held = {i.name: (i.sha256, i.bytes) for i in rec.call.inputs}
        for out in rec.result.outputs:
            if out["path"] != rec.result.log_path:
                held[out["path"]] = (out["sha256"], int(out["bytes"]))
        warm.held, warm.busy, warm.idle_since, warm.tag = held, None, self.clock(), rec.call.tag
        warm.sandbox_id, warm.handle = handle.ref, handle.to_json()

    def _settle_machine(self, rec: _Call, handle: TierHandle) -> None:
        """A call on a shared machine settled: it leaves the machine. A machine whose worker was lost or deleted is
        retired; a plain call leaves its machine (``_leave_machine``); an item's stays with its call, whose
        next waiting item takes it. A failed op leaves nothing a later call reads: each call has its own folder and every
        stored input is hash-checked on use, so the machine is kept."""
        warm = self._warm.get(handle.worker)
        if warm is None or not warm.shared:
            return   # retired already
        self._remove_rider(warm, rec.call_id)
        warm.calls += 1
        if handle.deleted_at is not None or (rec.result.error or {}).get("code") == "WORKER_LOST":
            self._retire_machine(warm)
        elif rec.parent is None:
            self._leave_machine(rec, warm)
            self._room_changed()   # a seat freed: a plain call of its scope waiting in line takes it (``_line_seat``)

    def _trim_for_create(self) -> None:
        """A new box is about to be made: idle workers past ``C`` are deleted now (``_trim_warm``), and the box's create
        waits for those deletes (``_trimmed``), so Azure never sees the new box beside the idle one leaving for it and
        refuses the create for room (21 Nov 2026: an idle machine is now kept ``MACHINE_IDLE_S`` after every call)."""
        task = self._spawn_free(self._trim_warm())
        if task is not None:
            self._trims.add(task)
            task.add_done_callback(self._trims.discard)

    async def _trimmed(self) -> None:
        """Returns once every trim started for a create so far has deleted what it chose (at once when none deletes)."""
        if self._trims:
            await asyncio.gather(*(asyncio.shield(t) for t in list(self._trims)), return_exceptions=True)

    async def _trim_warm(self) -> None:
        """No tenant keeps more than four idle warm workers, nor more than two idle states or three idle machines under
        one scope, and idle ones are deleted while the ACA workers alive would pass ``C``: idle machines first, then
        states, then warm workers, oldest first in each. The line is served first: machines that free at once are
        counted idle only once the calls waiting for them have taken theirs (21 Dec 2026: four freed in one step passed
        the cap of three, and one was deleted while a call in line was then given a new one)."""
        self._serve_line()
        idle = sorted((w for w in self._warm.values() if w.busy is None and w.sandbox_id is not None),
                      key=lambda w: w.idle_since or 0)
        now = self.clock()
        expired = [w for w in idle if w.stale(now)]
        idle = [w for w in idle if w not in expired]   # the rest is what could still be reused
        drop: list[_Warm] = []
        # a tenant's tree workers, each of its scopes' states, and each of its scopes' machines are capped apart
        caps = {"tree": WARM_IDLE_MAX, "state": STATE_IDLE_MAX, "machine": MACHINE_IDLE_MAX}
        per_group: dict[tuple, list[_Warm]] = {}
        for warm in idle:
            per_group.setdefault((warm.kind, warm.tenant) if warm.kind == "tree" else (warm.kind, warm.tenant, warm.tag),
                                 []).append(warm)
        for group, warms in per_group.items():
            drop += warms[:max(0, len(warms) - caps[group[0]])]
        alive = self._aca_running() + len(idle) - len(drop)
        order = {"machine": 0, "state": 1, "tree": 2}
        for warm in sorted(idle, key=lambda w: (order[w.kind], w.idle_since or 0)):
            if alive <= self.max_workers:
                break
            if warm not in drop:
                drop.append(warm)
                alive -= 1
        # every chosen worker leaves the warm set in this one synchronous step, before the first delete is awaited,
        # so a call picking a worker meanwhile can never take one that is being deleted (K4)
        claimed = [warm for warm in [*expired, *drop] if self._claim_drop(warm)]
        for warm in claimed:
            await self._delete_warm(warm)

    def _claim_drop(self, warm: _Warm) -> bool:
        """``idle -> dropping``: the worker leaves the warm set now, only while it is idle and still the one there."""
        if warm.busy is not None or self._warm.get(warm.name) is not warm:
            return False
        del self._warm[warm.name]
        warm.end_idle(self.clock())   # a state's last idle seconds are counted
        return True

    async def _drop_warm(self, warm: _Warm) -> None:
        if self._claim_drop(warm):
            await self._delete_warm(warm)

    async def _delete_warm(self, warm: _Warm) -> None:
        """Delete a worker already out of the warm set (``_claim_drop``)."""
        if not warm.handle:
            return
        handle = TierHandle.from_json(warm.handle)
        try:
            await self.tiers[warm.tier].delete(handle)
        except Exception:  # noqa: BLE001 - its own auto-delete ends it
            self._record_state(warm)
            return
        usage = self._usage_row(handle, warm.busy_core_s, warm.cls)
        self.ledger.append({"kind": "worker", **handle.worker_record(), **self._state_row(warm),
                            **({"usage": usage} if usage is not None else {})})

    @staticmethod
    def _state_row(warm: _Warm) -> dict[str, Any]:
        """A state's or a shared machine's own numbers on its ``worker`` ledger row: the seconds it sat idle (billed to
        no call), the calls it ran and a state's load."""
        if warm.shared:
            return {"machine": {"calls": warm.calls, "idle_s": round(warm.idle_s, 3)}}
        if not warm.state_key:
            return {}
        return {"state": {"key": warm.state_key, "calls": warm.calls, "idle_s": round(warm.idle_s, 3),
                          "load_s": warm.load_s}}

    def _record_state(self, warm: _Warm) -> None:
        if warm.state_key or warm.shared:
            self.ledger.append({"kind": "worker", "name": warm.name, **self._state_row(warm)})

    async def _pause(self, rec: Any, seconds: float) -> None:
        """The poll interval, cut short when the call is woken (a cancel)."""
        if seconds <= 0:
            await asyncio.sleep(0)
            return
        if rec is None:
            await asyncio.sleep(seconds)
            return
        try:
            await asyncio.wait_for(rec.wake.wait(), seconds)
        except asyncio.TimeoutError:
            pass
        rec.wake.clear()

    # -- sessions -----------------------------------------------------------------------------------------------

    def open_session(self, tenant: Tenant, request: SessionOpen, *, admission: Mapping[str, Any] | None = None) -> str:
        """A new session, or the one this key already names. A new ACA host with no unit free waits in line, its session
        ``starting`` (module docstring, Hosts and slots); refused like a call only for a GPU session with no free node
        or a tenant at its cap. ``admission`` is the group of the session's world as the service read it
        (``world.Worlds.admission``), None for a world in no group: a closed group's member is refused
        (``GROUP_CLOSED``), and a member its group's limits hold waits before it takes a slot or a unit (module
        docstring, Group admission)."""
        spec = self.ops.get(request.op)
        if spec is None or spec.tier not in self.tiers:
            raise RenderRefusal("OP_NOT_ALLOWED", f"{request.op} has no tier on this gateway", 503)
        self._refuse_deleting(tenant.name, request.scope, request.world)
        rsha = request_sha256(request.request_json())
        known = self._session_keys.get(self._session_key(tenant.name, request))
        if known is not None:
            if self._sessions[known].rec.request_sha256 != rsha:
                raise RenderRefusal("IDEMPOTENCY_CONFLICT", f"{request.idempotency_key} already names another session", 409)
            return known
        self._refuse_drained()
        group = None
        if admission is not None:
            if admission.get("state") == "closed":
                raise RenderRefusal("GROUP_CLOSED", f"group {admission.get('group')} of world {admission.get('world')} "
                                    "is closed: its members take no new session", 409)
            group = (tenant.name, upload_scope(request.scope), str(admission.get("world")), str(admission.get("group")))
        family_kind = SESSION_FAMILIES[request.op_family]["kind"]
        writer = (request.world is not None
                  and (request.world.scene is not None or family_kind == "world")
                  and request.world.sent.get("version") is None)
        if writer:
            holder = self._world_writer(tenant.name, request.scope, request.world.id)
            if holder is not None:
                raise RenderRefusal("WORLD_HELD", f"world {request.world.id} is held by session {holder.session_id}, "
                                    "its writing session: send calls to the world (POST /render/worlds/{id}/calls), close it, or "
                                    "open a reader with world.version", 409)
        # the group's declared priority governs its members' line, where the key may use it
        priority = (admission["priority"] if admission is not None and admission.get("priority") in tenant.priorities
                    else request.priority)
        gpu = spec.tier == "batch"
        plan = None if gpu else self._host_plan(tenant.name, request, spec)
        session_id = _new_id("rs_", tenant.name, request.idempotency_key, rsha)
        now = self.clock()
        world = None if request.world is None else {**request.world.record(), "writer": writer,
                                                    **({"actor": request.actor} if request.actor else {})}
        rec = SessionRecord(session_id=session_id, op_family=request.op_family, compute=request.compute, op=request.op,
                            idempotency_key=request.idempotency_key, request_sha256=rsha, priority=priority,
                            state="starting", idle_s=request.idle_s, max_s=request.max_s, tag=request.tag,
                            image_id=request.image_id, created_at=iso(now), expires_at=iso(now + request.max_s),
                            world=world)
        sess = _Session(request=request, tenant=tenant.name, rec=rec, gpu=gpu, last_activity=now, group=group,
                        admission=admission)
        self._seq += 1
        sess.seq = self._seq
        admit = group is None or self._admission_holds(sess) is None
        place = self._placement(tenant, sess, spec, plan) if admit else None   # its refusal comes before any record
        self._record_session(sess, first=True)
        self._sessions[session_id] = sess
        self._session_keys[self._session_key(tenant.name, request)] = session_id
        if admit:
            self._place(sess, spec, plan, place)
        else:
            sess.admitting, sess.admit_since = True, now
        self._spawn(sess, self._run_session(sess))
        self._world_woken(sess)
        return session_id

    def _host_plan(self, tenant: str, request: SessionOpen, spec: OpSpec) -> tuple[tuple[str, str | None, str | None, str], int, int]:
        """An ACA session's host key, its host's budget and its slot's reserve in GiB, or ``BAD_REQUEST`` for a reserve
        above the budget."""
        budget = self._host_budget(self.tiers[spec.tier], spec.cls)
        default = min(BLENDER_SESSION_DEFAULT_MEMORY_GIB, budget) if request.op_family == "blender" else budget
        memory = request.memory_gib or default
        if memory > budget:
            raise RenderRefusal("BAD_REQUEST", f"limits.memory_gib is at most {budget} GiB on a {spec.cls} host", 400)
        key = (tenant, self._session_scope(request), request.image_id or self.images.get(spec.image), spec.cls)
        return key, budget, memory

    def _placement(self, tenant: Tenant, sess: _Session, spec: OpSpec, plan: Any) -> tuple[_Host | None, bool]:
        """Where the session goes now: the host of its key that takes its slot, else whether a new host waits in line
        (True) or takes its unit now; the refusal of a GPU session with no free node or a tenant at its cap."""
        host = None
        if plan is not None:
            key, _, memory = plan
            host = self._host_for(key, memory)
        lined = False
        if host is None:
            lined = self._host_unit(tenant, spec, sess.rec.priority)
        return host, lined

    def _place(self, sess: _Session, spec: OpSpec, plan: Any, place: tuple[_Host | None, bool]) -> None:
        """The session takes its slot (on its host, or a new one that takes its unit or waits in line), or its GPU
        unit."""
        host, lined = place
        sess.lined = sess.lined or lined
        if sess.group is not None:
            self._admitted.setdefault(sess.group, []).append(self.clock())
        if sess.gpu:
            self._hold(sess.session_id, sess.rec.priority, sess.tenant, 1, True)
        else:
            key, budget, memory = plan
            self._take_slot(sess, host or self._new_host(sess, spec, key, budget, lined=lined), memory)
        if lined:
            self._serve_line()   # its host may be first in line already

    # -- group admission (module docstring, Group admission) ----------------------------------------------------

    def _group_waiters(self, group: tuple[str, str, str, str]) -> list[_Session]:
        return sorted((s for s in self._sessions.values() if s.group == group and s.admitting and s.rec.open),
                      key=lambda s: s.seq)

    def _admission_holds(self, sess: _Session) -> dict[str, Any] | None:
        """What holds a group's session from its slot now, or None: an earlier member of its group still waiting
        (members are admitted in the order they opened), ``max_in_flight`` (counted from this engine's own open
        sessions of the group that hold a place), or ``per_minute`` (the sessions the group admitted inside
        ``ADMISSION_WINDOW_S``). With it ``expected_wait_s``: exact for ``per_minute``, None (unknown) while it waits
        for an open session to close."""
        adm, group, now = sess.admission or {}, sess.group, self.clock()
        if group is None:
            return None
        times = [t for t in self._admitted.get(group, ()) if now - t < ADMISSION_WINDOW_S]
        if times:
            self._admitted[group] = times
        else:
            self._admitted.pop(group, None)
        waiters = [s for s in self._group_waiters(group) if s is not sess]
        place = sum(1 for s in waiters if s.seq < sess.seq)
        cap = adm.get("max_in_flight")
        flying = sum(1 for s in self._sessions.values() if s.group == group and s.rec.open and not s.admitting)
        if cap is not None and flying + place >= cap:
            return {"limit": "max_in_flight", "message": f"group {group[3]} has {flying} sessions open, its "
                    f"max_in_flight of {cap}" + (f", and {place} of its members wait ahead of this one" if place else "")
                    + "; this one takes its place as one of them closes", "expected_wait_s": None}
        rate = adm.get("per_minute")
        if rate is not None and len(times) + place >= rate:
            # the (place + 1)th window slot to free: the oldest admissions leave the window first
            nth = len(times) + place - rate
            free_at = (times[nth] if nth < len(times) else now) + ADMISSION_WINDOW_S * (1 + max(0, nth - len(times) + 1) // rate)
            return {"limit": "per_minute", "message": f"group {group[3]} admitted {len(times)} sessions in the last "
                    f"minute, its per_minute of {rate}" + (f", and {place} of its members wait ahead of this one"
                                                          if place else ""),
                    "expected_wait_s": max(0, math.ceil(free_at - now))}
        if place:
            return {"limit": "order", "message": f"{place} members of group {group[3]} opened before this one and "
                    "are admitted first", "expected_wait_s": 0}
        return None

    async def _admit(self, sess: _Session) -> bool:
        """A group's session waits until its group's limits admit it, then takes its place (``_place``): True once it
        has; False once it closed meanwhile, its group's hold outlasted ``LINE_MAX_S`` (it fails
        ``RENDER_CAPACITY_FULL``), or its place was refused (it fails with that refusal)."""
        tenant, spec = self._tenant(sess.tenant), self.ops[sess.rec.op]
        error = None
        while True:
            async with self._room:
                if not sess.rec.open:
                    return False
                hold = self._admission_holds(sess)
                if hold is None:
                    break
                if self.clock() - (sess.admit_since or self.clock()) >= LINE_MAX_S:
                    error = {"code": "RENDER_CAPACITY_FULL", "message": f"this session waited {LINE_MAX_S // 60} "
                             f"minutes for its group's admission ({hold['message']}); nothing ran and nothing is charged"}
                    break
                try:
                    await asyncio.wait_for(self._room.wait(), LINE_CHECK_S)
                except asyncio.TimeoutError:
                    pass
        if error is None:
            plan = None if sess.gpu else self._host_plan(sess.tenant, sess.request, spec)
            try:
                place = self._placement(tenant, sess, spec, plan)
            except RenderRefusal as refusal:
                error = refusal.doc()
        if error is not None:
            await self._end_session(sess, "failed", "open", error)   # still ``admitting``: it held nothing
            sess.admitting = False
            self._room_changed()
            return False
        sess.admitting = False
        sess.lined = True   # its life starts when it takes its place (``_wait_for_host``)
        self._place(sess, spec, plan, place)
        if sess.gpu:
            sess.started = self.clock()
        self._room_changed()   # the next member of its group may be admitted now
        return True

    def _session_waiting(self, sess: _Session) -> dict[str, Any] | None:
        """``waiting`` for an open session with no machine yet (``SessionRecord.waiting``), or None."""
        if not sess.rec.open:
            return None
        if sess.admitting:
            hold = self._admission_holds(sess) or {"limit": "order", "message": "it is admitted next",
                                                   "expected_wait_s": 0}
            return {"code": "GROUP_ADMISSION", "message": hold["message"], "group": sess.group[3],
                    "limit": hold["limit"], "expected_wait_s": hold["expected_wait_s"],
                    "since": iso(sess.admit_since) if sess.admit_since is not None else None}
        host = sess.host
        if host is None or host.lined_since is None:
            return None
        line = self._in_line()
        ahead = line.index(host) if host in line else len(line)
        jobs = "1 job is" if ahead == 1 else f"{ahead} jobs are"
        return {"code": "RENDER_MACHINES_BUSY", "message": f"{jobs} ahead of this session's machine in line; it "
                "starts as a machine frees", "ahead": ahead, "since": iso(host.lined_since),
                **self._expected_doc(ahead, host.priority)}

    # -- hosts and slots (module docstring, Hosts and slots) ----------------------------------------------------

    @staticmethod
    def _session_scope(request: SessionOpen) -> str | None:
        """A session's scope: the caller's scope, else its tag. It keys the session's host and its units."""
        return request.scope or request.tag

    @staticmethod
    def _host_budget(tier: Any, cls: str) -> int:
        """The GiB a host's slots may reserve: its class's memory less ``HOST_RESERVE_GIB``, at least 1."""
        return max(1, int(tier.size(cls).get("gib", 0)) - HOST_RESERVE_GIB)

    def _host_for(self, key: tuple[str, str | None, str | None, str], memory_gib: int) -> _Host | None:
        """The fullest host of this key that takes a slot of this reserve now, ties to the oldest; None for none. A
        session that names neither scope nor tag has nothing that says whose it is, so its key matches no host: it gets
        a host of its own, and that host takes no other slot."""
        if key[1] is None:
            return None
        now = self.clock()
        fits = [h for h in self._session_hosts.values() if h.key == key and h.takes(memory_gib, now)]
        return min(fits, key=lambda h: (-len(h.slots), h.asked_at), default=None)

    def _host_unit(self, tenant: Tenant, spec: OpSpec, priority: str) -> bool:
        """Whether a new host for a session of this tenant, op and priority waits in line for its unit (True) or may
        take one now (False), or the refusal: a GPU session with no free node, or ``RENDER_TENANT_BUSY``. An ACA host
        waits in line, as a call does, when the pool has no unit for it or others already wait there (module
        docstring, Hosts and slots)."""
        try:
            if spec.tier == "batch":
                self._grant(tenant, spec, priority, 1, record=False)
                return False
            self._tenant_room(tenant)
            if self._in_line():
                return True
            self._grant(tenant, spec, priority, 1, record=False)
            return False
        except CapacityRefusal as refusal:
            if spec.tier == "batch" or refusal.code != "RENDER_CAPACITY_FULL":
                self._count_refusal()
                raise
            return True

    def _new_host(self, sess: _Session, spec: OpSpec, key: tuple[str, str | None, str | None, str],
                  budget: int, *, lined: bool) -> _Host:
        """A new host for this session: holding the unit ``_grant`` allowed, its create started now, or (``lined``)
        waiting in the engine's line for its unit, which starts its create (``_start_host``)."""
        name = f"host-{sess.session_id}"
        while name in self._session_hosts:   # the session asked for a host before (its first was unfenced)
            name += "x"
        host = _Host(name=name, key=key, tier=spec.tier, budget_gib=budget, asked_at=self.clock(), op=spec.name,
                     priority=sess.rec.priority, group=sess.group, holds_slots=self.tiers[spec.tier].holds_slots)
        self._session_hosts[name] = host
        if lined:
            self._seq += 1
            host.lined_since, host.seq = self.clock(), self._seq
        else:
            self._start_host(host)
        return host

    def _start_host(self, host: _Host) -> None:
        """The host takes its unit and its create starts."""
        host.lined_since = None
        self._hold(host.name, host.priority, host.key[0], 1, False)
        self._trim_for_create()
        host.task = self._spawn_free(self._make_host(host, self.ops[host.op]))

    def _lined_hosts(self) -> list[_Host]:
        """The session hosts waiting in line for their unit, each with a session still open on it."""
        return [h for h in self._session_hosts.values() if h.lined_since is not None and not h.gone and h.slots]

    def _host_grant(self, host: _Host, units: Mapping[tuple[str, str | None], int],
                    lined: Mapping[tuple[str, str | None], int]) -> bool:
        """The unit for a host in line now, if the pool and its tenant and scope's fair share allow it, as
        ``_line_grant`` for a call."""
        try:
            free = self._grant(self._tenant(host.key[0]), self.ops[host.op], host.priority, 1, record=False)
        except RenderRefusal:
            return False
        key = host.key[:2]
        if free < 1 or (self._others_in(lined, key) and units.get(key, 0) + 1 > self._share_cap(host.priority)):
            return False
        self._start_host(host)
        return True

    async def _wait_for_host(self, sess: _Session) -> bool:
        """A session whose host waits in line waits with it (module docstring, Hosts and slots): True at once for a
        host that holds its unit, else once it takes one, and the session's life starts then (``started``; its
        ``expires_at`` moves to that moment plus ``max_s``). False once the session closed meanwhile, or ended
        ``RENDER_CAPACITY_FULL`` after ``LINE_MAX_S`` in line with nothing made."""
        waited = sess.lined   # its host was made in line: its life starts when the host takes its unit
        while True:
            async with self._room:
                self._serve_line()
                host = sess.host
                if not sess.rec.open:
                    return False
                if host.lined_since is None:
                    break
                waited = True
                if self.clock() - host.lined_since < LINE_MAX_S:
                    try:
                        await asyncio.wait_for(self._room.wait(), LINE_CHECK_S)
                    except asyncio.TimeoutError:
                        pass
                    continue
            await self._end_session(sess, "failed", "open", self._line_expired())
            self._room_changed()
            return False
        if waited:
            now = self.clock()
            if sess.started is None:   # the first unit it takes: a later slot's host waits for nothing it counts
                sess.started = now
            sess.last_activity = now
            sess.rec = dc_replace(sess.rec, expires_at=iso(now + sess.rec.max_s))
            self._record_session(sess)
        return True

    def _take_slot(self, sess: _Session, host: _Host, memory_gib: int) -> None:
        index = min(set(range(1, host.max_slots + 1)) - set(host.slots))
        host.slots[index], host.reserves[index] = sess.session_id, memory_gib
        sess.host, sess.slot, sess.memory_gib = host, index, memory_gib

    async def _make_host(self, host: _Host, spec: OpSpec) -> None:
        """The host's one create; a create Azure refuses is asked again as a session's open (``SESSION_FULL_TRIES``)
        while a session waits on it."""
        tier, tenant = self.tiers[host.tier], self._tenant(host.key[0])
        if host.gone or not host.slots:
            return
        host.creating = True
        await self._trimmed()
        for wait in (*AZURE_FULL_RETRY_S[:SESSION_FULL_TRIES], None):
            try:
                host.handle = await tier.prepare(spec, host.name, tenant=tenant.name, tag=host.key[1],
                                                 image_id=host.key[2], hosts=self._hosts(tenant, spec),
                                                 stop=lambda: host.gone or not host.slots)
                return
            except CreateRefused as refusal:   # Azure has no room now: ask again shortly, then end
                self._full_at, self._full_why = self.clock(), refusal.message
                if wait is None or host.gone or not host.slots:
                    raise
                await self._pause(None, wait)

    async def _open_slot(self, sess: _Session, worker: Any, doc: WorkerSession) -> TierHandle | None:
        """The session's slot started on its host once the host is made; None when the session closed meanwhile. The
        first slot to open reads the host's fence; on a host without one the others are placed again."""
        spec, tier = self.ops[sess.rec.op], self.tiers[self.ops[sess.rec.op].tier]
        while True:
            if not await self._wait_for_host(sess):
                return None
            host = sess.host
            try:
                await asyncio.shield(host.task)
            except asyncio.CancelledError:
                if sess.rec.open:
                    raise
                return None   # every session left before its create was asked: it was dropped
            first, handle = False, None
            async with host.first:
                if not sess.rec.open:
                    return None
                if host.fenced is None:
                    first, handle = True, await self._start_slot(sess, host, worker, doc, tier)
                    host.fenced = bool(handle.data.get("fenced"))
            if first:
                return handle
            if host.fenced:
                return await self._start_slot(sess, host, worker, doc, tier)
            # an unfenced host keeps its first slot only: this one goes to the fullest other host, or a new one
            host.slots.pop(sess.slot, None)
            host.reserves.pop(sess.slot, None)
            await self._drop_if_empty(host)
            other = self._host_for(host.key, sess.memory_gib)
            if other is None:
                lined = self._host_unit(self._tenant(sess.tenant), spec, sess.rec.priority)
                other = self._new_host(sess, spec, host.key, host.budget_gib, lined=lined)
            self._take_slot(sess, other, sess.memory_gib)

    async def _start_slot(self, sess: _Session, host: _Host, worker: Any, doc: WorkerSession, tier: Any) -> TierHandle:
        slot = Slot(id=sess.session_id, index=sess.slot, memory_gib=sess.memory_gib, host=True)
        sess.opening = True
        try:
            handle = await tier.open_session(dc_replace(worker, name=host.name, sandbox_id=host.handle.ref, slot=slot),
                                             self._session_json(sess, doc), sess.session_id)
        except BaseException:
            host.draining = True   # a slot start that failed: the host takes no new slot
            sess.opening = False
            if not sess.rec.open:   # closed while it started: its end left the index to this opener
                await self._leave_host(sess)
            raise
        sess.opening = False
        if host.fenced is not None and not handle.data.get("fenced"):
            host.draining = True
        return handle

    # -- a work session's home snapshot (a cache: worker/session_snapshot.py) ----------------------------------------

    @staticmethod
    def _session_json(sess: _Session, doc: WorkerSession) -> dict[str, Any]:
        """The session file, with the snapshot offer under ``snapshot`` for the tier to write apart as
        ``work/snapshot.json`` (never into ``session.json``, which an image without snapshots would refuse)."""
        body = doc.to_json()
        return body if sess.offer is None else {**body, "snapshot": sess.offer}

    def _snapshot_for(self, sess: _Session, image_id: str | None) -> tuple[_Session, Mapping[str, Any]] | None:
        """The newest unexpired snapshot another ``work`` session of the same tenant, scope, world and image took."""
        world, now, best = sess.rec.world or {}, self.clock(), None
        for other in self._sessions.values():
            snap = other.rec.snapshot
            if (other is sess or not snap or other.tenant != sess.tenant or other.rec.op_family != sess.rec.op_family
                    or scope_of(other.request.scope) != scope_of(sess.request.scope)
                    or (other.rec.world or {}).get("id") != world.get("id") or snap.get("image_id") != image_id
                    or (unix_of(snap.get("expires_at")) or 0) <= now):
                continue
            if best is None or (unix_of(snap.get("taken_at")) or 0) > (unix_of(best[1].get("taken_at")) or 0):
                best = (other, snap)
        return best

    async def _snapshot_offer(self, sess: _Session, image_id: str | None) -> dict[str, Any] | None:
        """A ``work`` session's offer: the newest snapshot of its tenant, scope, world and image to restore (a read link
        and its hash), and a staging slot for its own. None for any other session, or when staging signs nothing: a
        cache that is not there is a cold open, never a failed one."""
        if (SESSION_FAMILIES.get(sess.rec.op_family) or {}).get("kind") != "world" or not sess.rec.world:
            return None
        ttl = sess.rec.max_s + LINK_MARGIN_S
        try:
            slot = (await self.staging.output_slots(sess.tenant, f"{sess.session_id}-snapshot", 1, 1, ttl,
                                                    scope=upload_scope(sess.request.scope)))[0]
            put = {"url": slot["url"], "kind": slot["kind"], "max_bytes": int(slot["max_bytes"])}
            sess.snapshot_blob = slot["blob"]
            restore = None
            found = self._snapshot_for(sess, image_id)
            if found is not None:
                snap = found[1]
                link = (await self.staging.read_links({snap["blob"]: SESSION_LOAD_S + LINK_MARGIN_S}))[snap["blob"]][0]
                restore = {"url": link, "sha256": snap["sha256"], "bytes": int(snap["archive_bytes"]),
                           "session_id": found[0].session_id}
        except Exception:  # noqa: BLE001 - staging that signs nothing: the session opens cold, as with no snapshot
            sess.snapshot_blob = None
            return None
        return {"restore": restore, "put": put}

    def _snapshot_taken(self, sess: _Session, state: Mapping[str, Any] | None) -> None:
        """A snapshot the worker reported taken (``snapshot_taken`` in its ready state), recorded on the session with
        the image it ran on and when its offer ends. A report that is not well formed, or with no slot of ours, is left."""
        taken = (state or {}).get("snapshot_taken")
        if not isinstance(taken, dict) or sess.snapshot_blob is None:
            return
        digest, size, held = taken.get("sha256"), taken.get("archive_bytes"), taken.get("bytes")
        if (not isinstance(digest, str) or not SHA256_RE.fullmatch(digest) or not isinstance(size, int)
                or not isinstance(held, int) or not 0 < size <= OUTPUT_MAX_BYTES or held < 0
                or (sess.rec.snapshot or {}).get("sha256") == digest):
            return
        now = self.clock()
        snapshot = {"blob": sess.snapshot_blob, "sha256": digest, "archive_bytes": size, "bytes": held,
                    "image_id": sess.handle.image_id if sess.handle else sess.rec.image_id,
                    "taken_at": iso(now), "expires_at": iso(now + SNAPSHOT_TTL_S)}
        sess.rec = dc_replace(sess.rec, snapshot=snapshot)
        self._record_session(sess)

    async def _leave_host(self, sess: _Session) -> None:
        """The ended session's slot leaves its host: its index and reserve are released when the slot is proved gone
        (or never started), else kept and the host drains. A host with no open session left is deleted: now when its
        create has ended (or was never asked, which is then dropped), else once it ends."""
        host = sess.host
        if host is None or sess.opening:
            return
        host.quiet.discard(sess.session_id)
        if sess.handle is None or sess.handle.deleted_at is not None:
            host.slots.pop(sess.slot, None)
            host.reserves.pop(sess.slot, None)
        else:
            host.draining = True
        await self._drop_if_empty(host)

    async def _drop_if_empty(self, host: _Host) -> None:
        if host.gone or any(self._sessions[sid].rec.open for sid in host.slots.values() if sid in self._sessions):
            return
        if host.task is not None and not host.task.done():
            if host.creating:
                self._spawn_free(self._delete_host(host))
                return
            host.task.cancel()   # nothing was asked of the tier yet
            host.task = None
        await self._delete_host(host)

    async def _delete_host(self, host: _Host) -> None:
        """The host's machine deleted once its create has ended, then its unit freed."""
        if host.gone:
            return
        host.gone = True
        try:
            if host.task is not None:
                await asyncio.gather(asyncio.shield(host.task), return_exceptions=True)
            if host.handle is not None and host.handle.deleted_at is None:
                await self.tiers[host.tier].delete(host.handle)
        except Exception:  # noqa: BLE001 - its own auto-delete, or the next sweep, removes it
            pass
        finally:
            if self._session_hosts.get(host.name) is host:
                del self._session_hosts[host.name]
            self._free(host.name)

    async def _lose_host(self, host: _Host) -> None:
        """A slot read ``lost``: the machine is gone for every slot on it, which all end now."""
        host.draining = True
        now = self.clock()
        for sid in list(host.slots.values()):
            other = self._sessions.get(sid)
            if other is None or not other.rec.open:
                continue
            if other.handle is not None and other.handle.deleted_at is None:
                other.handle.deleted_at = now   # the machine goes with it: no slot end is asked of it
            await self._end_session(other, "closed", "SESSION_LOST",
                                    {"code": "SESSION_LOST", "message": f"{host.name}, the session's machine, was lost"})

    def session(self, session_id: str) -> SessionRecord:
        """The session's record; one another gateway holds as its ledger last said (``peers``)."""
        sess = self._sessions.get(session_id)
        if sess is None:
            return self._peer_session(session_id).rec
        waiting = self._session_waiting(sess)
        return sess.rec if waiting is None else dc_replace(sess.rec, waiting=waiting)

    def session_owner(self, session_id: str) -> tuple[str, str]:
        """The tenant and the scope (``upload_scope`` of the scope it was opened in) a session belongs to."""
        sess = self._sessions.get(session_id) or self._peer_session(session_id)
        return sess.tenant, upload_scope(sess.request.scope)

    def _peer_session(self, session_id: str) -> _Session:
        row = self._peer_seen.sessions.get(session_id) if self._peer_seen is not None else None
        try:
            if row is not None:
                return self._session_from_row(row[1])
        except (KeyError, TypeError, ValueError, RenderRefusal):
            pass
        raise RenderRefusal("SESSION_NOT_FOUND", f"no render session {session_id}", 404)

    def sessions(self, tenant: str, scope: str, tag: str | None = None) -> list[SessionRecord]:
        """The tenant's sessions opened in ``scope`` (``upload_scope``), with ``tag`` when one is named."""
        theirs = []
        if self._peer_seen is not None:   # the other gateways' (``peers``)
            for sid in self._peer_seen.sessions:
                if sid not in self._sessions:
                    try:
                        theirs.append(self._peer_session(sid))
                    except RenderRefusal:
                        continue
        return [s.rec for s in [*self._sessions.values(), *theirs] if s.tenant == tenant
                and (tag is None or s.rec.tag == tag) and upload_scope(s.request.scope) == scope]

    def session_call(self, tenant: Tenant, session_id: str, call: RenderCall) -> str:
        """A call against the session's loaded scene: refused while it loads (``SESSION_STARTING``), while another
        call runs (``SESSION_BUSY``) or once it ended (``SESSION_CLOSED``); a repeat key reattaches."""
        sess = self._sessions.get(session_id)
        if sess is None or sess.tenant != tenant.name:
            raise RenderRefusal("SESSION_NOT_FOUND", f"no render session {session_id}", 404)
        body = call.to_json()
        rsha = request_sha256(body)
        known = self._keys.get((tenant.name, upload_scope(sess.request.scope), call.idempotency_key))
        if known is not None:
            if self._calls[known].result.request_sha256 != rsha:
                raise RenderRefusal("IDEMPOTENCY_CONFLICT", f"{call.idempotency_key} already names another request", 409)
            return known
        if not sess.rec.open:
            raise RenderRefusal("SESSION_CLOSED", f"session {session_id} is {sess.rec.state}", 409)
        if sess.rec.state == "starting":
            raise BusyRefusal("SESSION_STARTING", f"session {session_id} is still loading its scene",
                              retry_after_s=SESSION_BUSY_RETRY_S * 2)
        if sess.rec.busy is not None:
            raise BusyRefusal("SESSION_BUSY", f"session {session_id} is running {sess.rec.busy}",
                              retry_after_s=SESSION_BUSY_RETRY_S)
        call_id = _new_id("rc_", tenant.name, call.idempotency_key, rsha)
        rec = self._new_call(call, tenant.name, call_id, rsha, units=0, gpu=False)
        self._record(rec, first=True)
        self._register(rec)
        for child_id in rec.children:
            self._record(self._calls[child_id], first=True)
        sess.rec = dc_replace(sess.rec, busy=call_id, calls=(*sess.rec.calls, call_id), last_call_at=iso(self.clock()))
        sess.last_activity = self.clock()
        self._record_session(sess)
        self._spawn(rec, self._run(rec))   # its items, if any, run one after another in the session (it holds no unit)
        return call_id

    # -- turns on a world (module docstring, Turns) ---------------------------------------------------------------

    def world_session(self, tenant: str, scope: Any, world_id: str, idempotency_key: Any) -> SessionRecord:
        """The session a call sent to the world goes to: the one an accepted key's call went to, whatever became of it,
        else the world's writing session; ``WORLD_NOT_OPEN`` with none."""
        scope = upload_scope(scope)   # an invalid scope is refused before any key or world is looked up
        known = self._keys.get((tenant, scope, idempotency_key)) if isinstance(idempotency_key, str) else None
        if known is not None and self._calls[known].call.session_id in self._sessions:
            return self._sessions[self._calls[known].call.session_id].rec
        sess = self._world_writer(tenant, scope, world_id)
        if sess is None:
            raise RenderRefusal("WORLD_NOT_OPEN", f"world {str(world_id)[:64]} has no writing session open: open a "
                                "session on the world (world: {id}, no version), then send again", 409)
        return sess.rec

    def world_call(self, tenant: Tenant, scope: Any, world_id: str, call: RenderCall, if_version: int | None) -> str:
        """A call sent to the world, run on its writer in the order accepted: now when the writer is free, else after
        the calls already waiting (at most ``WORLD_LINE_MAX``, then ``SESSION_BUSY``). A repeat key answers its call
        id first; ``if_version`` is part of the request hash only when sent."""
        body = call.to_json()
        if if_version is not None:
            body["if_version"] = if_version
        rsha = request_sha256(body)
        known = self._keys.get((tenant.name, upload_scope(scope), call.idempotency_key))
        if known is not None:
            if self._calls[known].result.request_sha256 != rsha:
                raise RenderRefusal("IDEMPOTENCY_CONFLICT", f"{call.idempotency_key} already names another request", 409)
            return known
        sess = self._world_writer(tenant.name, scope, world_id)
        if sess is None or sess.session_id != call.session_id:
            raise RenderRefusal("WORLD_NOT_OPEN", f"world {world_id} has no writing session open", 409)
        if sess.rec.state == "starting":
            raise BusyRefusal("SESSION_STARTING", f"session {sess.session_id} is still loading its scene",
                              retry_after_s=SESSION_BUSY_RETRY_S * 2)
        if len(sess.line) >= WORLD_LINE_MAX:
            raise BusyRefusal("SESSION_BUSY", f"world {world_id} has {WORLD_LINE_MAX} calls waiting for their turn",
                              retry_after_s=SESSION_BUSY_RETRY_S)
        call_id = _new_id("rc_", tenant.name, call.idempotency_key, rsha)
        rec = self._new_call(call, tenant.name, call_id, rsha, units=0, gpu=False)
        rec.if_version = if_version
        self._record(rec, first=True)
        self._register(rec)
        for child_id in rec.children:
            self._record(self._calls[child_id], first=True)
        sess.rec = dc_replace(sess.rec, calls=(*sess.rec.calls, call_id), last_call_at=iso(self.clock()))
        sess.last_activity = self.clock()
        if sess.rec.busy is None and not sess.line:
            self._take_turn(sess, rec)
        else:
            sess.line.append(rec)
            sess.rec = dc_replace(sess.rec, line=tuple(r.call_id for r in sess.line))
            self._record_session(sess)
        return call_id

    def _take_turn(self, sess: _Session, rec: _Call) -> None:
        """``rec`` becomes the call the session runs; its task checks the turn first (``_world_turn``)."""
        sess.rec = dc_replace(sess.rec, busy=rec.call_id, line=tuple(r.call_id for r in sess.line))
        self._record_session(sess)
        self._spawn(rec, self._world_turn(sess, rec))

    def _next_turn(self, sess: _Session) -> None:
        """The first waiting world call takes the turn the call before it left (it settled, save and commit included)."""
        if sess.rec.open and sess.rec.busy is None and sess.line:
            self._take_turn(sess, sess.line.pop(0))

    def _leave_world_line(self, rec: _Call) -> bool:
        """A waiting world call taken out of its session's line; False for a call that waits in none."""
        sess = self._sessions.get(rec.call.session_id or "")
        if sess is None or rec not in sess.line:
            return False
        sess.line.remove(rec)
        sess.rec = dc_replace(sess.rec, line=tuple(r.call_id for r in sess.line))
        self._record_session(sess)
        return True

    async def _world_turn(self, sess: _Session, rec: _Call) -> None:
        """A world call at its turn: nothing runs when its writer detached or ended meanwhile (``WORLD_NOT_OPEN``) or
        when its ``if_version`` finds the scene changed since (``WORLD_MOVED`` naming the scene); else it runs as a
        session call."""
        try:
            if not self._writes(sess):
                raise RenderRefusal("WORLD_NOT_OPEN", f"world {sess.rec.world['id']} has no writing session open "
                                    f"since {sess.session_id} {'detached' if sess.rec.open else 'ended'}", 409)
            if rec.if_version is not None:
                await self._scene_unchanged(sess, rec.if_version)
        except RenderRefusal as refusal:
            try:
                await self._settle_open_items(rec, "failed", self._failure(refusal))
                await self._settle(rec, "failed", self._failure(refusal))
            finally:
                rec.done.set()
            return
        await self._run(rec)

    async def _scene_unchanged(self, sess: _Session, since: int) -> None:
        """``WORLD_MOVED`` when the session's scene path was touched between version ``since`` and the head, or when
        ``since`` is above the head (a lost race: nothing can have been read there)."""
        world, scope = sess.rec.world, sess.request.scope
        if self.worlds is None:
            raise RenderRefusal("RENDER_NOT_CONFIGURED", "this engine keeps no worlds", 503)

        def check() -> None:
            head = self.worlds.record(sess.tenant, scope, world["id"], None)
            try:
                base = self.worlds.record(sess.tenant, scope, world["id"], since)
            except RenderRefusal as refusal:
                if refusal.code != "WORLD_NOT_FOUND":
                    raise
                raise RenderRefusal("WORLD_MOVED", f"world {world['id']} is at version {head['version']}, not {since}",
                                    409, details={"head": head["version"], "paths": []}) from None
            changed = touched(base["files"], head["files"])
            scene = world.get("scene")
            if scene is not None:
                if scene in changed:
                    raise RenderRefusal("WORLD_MOVED", f"world {world['id']} is at version {head['version']}: these paths "
                                        f"changed since version {since}: {scene}", 409,
                                        details={"head": head["version"], "paths": [scene]})
            elif changed:
                listed = sorted(changed)
                raise RenderRefusal("WORLD_MOVED", f"world {world['id']} is at version {head['version']}: these paths "
                                    f"changed since version {since}: {', '.join(listed[:10])}", 409,
                                    details={"head": head["version"], "paths": listed})
        try:
            await asyncio.get_running_loop().run_in_executor(None, check)
        except RenderRefusal:
            raise
        except Exception as error:  # noqa: BLE001 - a store that failed the read runs nothing, and says so
            raise RenderRefusal("STAGING_UNAVAILABLE", f"the world store did not answer: {type(error).__name__}",
                                503) from None

    # -- presence on a world (module docstring, Turns) ------------------------------------------------------------

    def _on_world(self, tenant: str, scope: Any, world_id: str) -> list[_Session]:
        scope = scope_of(scope)
        return [s for s in self._sessions.values() if s.tenant == tenant and s.rec.open and s.rec.world is not None
                and s.rec.world["id"] == world_id and scope_of(s.request.scope) == scope]

    def world_open(self, tenant: str, scope: Any, world_id: str) -> bool:
        """Whether a session of this tenant and scope is open on the world, here or on another gateway (``peers``,
        whose wakes reach this one through ``bus.Bus``): the change feed holds a wait only then, so a watcher never
        keeps the engine up by itself."""
        return bool(self._on_world(tenant, scope, world_id)) or bool(self.world_users(tenant, scope, world_id)["sessions"])

    def world_presence(self, tenant: str, scope: Any, world_id: str) -> dict[str, Any]:
        """``{writer: {session_id, state, version, detached?, actor, busy?: {call_id, actor}, line: [{call_id,
        actor}]} or null, readers: [{session_id, version, actor}]}``, read from the open session records now."""
        def who(call_id: str) -> dict[str, Any]:
            rec = self._calls.get(call_id)
            return {"call_id": call_id, "actor": rec.call.actor if rec is not None else None}
        writer, readers = None, []
        for sess in self._on_world(tenant, scope, world_id):
            world = sess.rec.world
            if not world.get("writer"):
                readers.append({"session_id": sess.session_id, "version": world["version"],
                                "actor": world.get("actor")})
                continue
            writer = {"session_id": sess.session_id, "state": sess.rec.state, "version": world["version"],
                      **({"detached": world["detached"]} if world.get("detached") else {}),
                      "actor": world.get("actor"), **({"busy": who(sess.rec.busy)} if sess.rec.busy else {}),
                      "line": [who(r.call_id) for r in sess.line]}
        return {"writer": writer, "readers": readers}

    def mark_deleting(self, tenant: str, scope: Any, world_id: str) -> tuple[str, str, str]:
        """Mark the world as being deleted until ``unmark_deleting``; a second delete of it meanwhile is refused."""
        key = (tenant, scope_of(scope), world_id)
        if key in self._deleting:
            raise RenderRefusal("WORLD_HELD", f"world {world_id} is being deleted", 409)
        self._deleting.add(key)
        return key

    def unmark_deleting(self, key: tuple[str, str, str]) -> None:
        self._deleting.discard(key)

    def _refuse_deleting(self, tenant: str, scope: Any, world: Any) -> None:
        if world is not None and (tenant, scope_of(scope), world.id) in self._deleting:
            raise RenderRefusal("WORLD_HELD", f"world {world.id} is being deleted", 409)

    def world_users(self, tenant: str, scope: Any, world_id: str) -> dict[str, list[dict[str, Any]]]:
        """``{sessions: [{session_id, writer, actor}], calls: [{call_id, actor}]}``: who holds the world in this
        process now, read from the open records: every open session on it, writer or reader, and every unsettled call
        that loaded one of its versions. A delete is refused while any is there, since each signs the world's files
        again from the store on every attempt. Another gateway's open sessions and unsettled calls on it count too, as
        its ledger last showed (``peers``)."""
        scope = scope_of(scope)
        theirs = []
        if self._peer_seen is not None:
            for sid in self._peer_seen.sessions:
                if sid in self._sessions:
                    continue
                try:
                    theirs.append(self._peer_session(sid))
                except RenderRefusal:
                    continue
        on = [s for s in [*self._on_world(tenant, scope, world_id), *theirs]
              if s.rec.open and s.rec.world is not None and s.rec.world.get("id") == world_id
              and s.tenant == tenant and scope_of(s.request.scope) == scope]
        sessions = [{"session_id": s.session_id, "writer": bool(s.rec.world.get("writer")),
                     "actor": s.rec.world.get("actor")} for s in on]
        calls = [{"call_id": rec.call_id, "actor": rec.call.actor}
                 for rec in [*self._open_calls(), *(r for r in self._peer_records() if not r.result.terminal)]
                 if rec.parent is None and rec.tenant == tenant and rec.call.world is not None
                 and rec.call.world.id == world_id and scope_of(rec.call.scope) == scope]
        return {"sessions": sessions, "calls": calls}

    def _world_woken(self, sess: _Session) -> None:
        """The world's change-feed waiters answer: its writer opened, ended or detached."""
        world = sess.rec.world
        if self.worlds is not None and world is not None and world.get("writer"):
            self.worlds.wake(sess.tenant, sess.request.scope, world["id"])

    # -- worlds in sessions (module docstring, Worlds in sessions) ------------------------------------------------

    @staticmethod
    def _writes(sess: _Session) -> bool:
        """An open session that is its world's writer and has not detached: the hold, read from the record itself."""
        world = sess.rec.world
        return sess.rec.open and world is not None and bool(world.get("writer")) and not world.get("detached")

    def _world_writer(self, tenant: str, scope: str | None, world_id: str) -> _Session | None:
        """The session that holds this tenant's world in this scope, or None."""
        scope = scope_of(scope)
        return next((s for s in self._sessions.values() if s.tenant == tenant and self._writes(s)
                     and s.rec.world["id"] == world_id and scope_of(s.request.scope) == scope), None)

    def _saved_scene(self, rec: _Call) -> tuple[str, Mapping[str, Any]] | None:
        """The staging blob and output row of the ``out/scene.blend`` a save call wrote, or None (none written, or
        written to a caller's own slot, which the engine does not read)."""
        blob = ((rec.grants or {}).get("output_blobs") or {}).get(SAVED_SCENE)
        row = next((o for o in rec.result.outputs if o["path"] == SAVED_SCENE), None)
        return None if blob is None or row is None else (blob, row)

    async def _world_save_call(self, rec: _Call) -> _Call:
        """The session's ``save`` after an exec, run now as the engine's own call: its own record and meters, its
        outputs in staging, no caller slots, and never a caller's call (no key, no listing, not in the session's
        ``calls``)."""
        call = dc_replace(rec.call, params={"save": True}, items=(), slots=None,
                          idempotency_key=f"{rec.call.idempotency_key}#save")
        save = self._new_call(call, rec.tenant, f"{rec.call_id}-save", request_sha256(call.to_json()), units=0,
                              gpu=False)
        save.parent, save.internal = rec.call_id, "world_save"
        save.result = _replace(save.result, internal=save.internal)   # the record a caller fetches says so too
        self._calls[save.call_id] = save
        self._record(save, first=True)
        await self._run(save)
        return save

    async def _world_saved(self, rec: _Call) -> dict[str, Any] | None:
        """For an ``exec`` or ``save`` the worker answered in a world's writing session: the scene saved and written
        into the world as its next version, and the result's ``world`` (``{id, version}``, or with ``detached`` once
        the session no longer saves). None for every other session call, whose result names no world."""
        sess = self._sessions.get(rec.call.session_id)
        world = sess.rec.world if sess is not None else None
        if world is None or not world.get("writer"):
            return None
        if (rec.grants or {}).get("held") is not None:   # the exec brought the world's files into the live scene
            sess.held = dict(rec.grants["held"])
        stale: dict[str, list[str]] = {}
        if not world.get("detached"):
            sess.writing = True
            try:
                saved = self._saved_scene(rec) if rec.call.params == {"save": True} else None
                if saved is None:
                    save = await self._world_save_call(rec)
                    if save.result.state != "succeeded":
                        raise RenderRefusal((save.result.error or {}).get("code") or "UNKNOWN_OUTCOME",
                                            f"the save of {rec.call_id} ended {save.result.state}")
                    saved = self._saved_scene(save)
                    if saved is None:
                        raise RenderRefusal("UNKNOWN_OUTCOME", f"the save of {rec.call_id} wrote no {SAVED_SCENE}")
                if self.worlds is None:
                    raise RenderRefusal("RENDER_NOT_CONFIGURED", "this engine keeps no worlds", 503)
                blob, row = saved
                link = (await self.staging.read_links({blob: WORLD_COPY_LINK_S}))[blob][0]
                scene = {"path": world["scene"], "url": link, "sha256": row["sha256"], "bytes": int(row["bytes"])}
                actor = rec.call.actor or sess.request.actor   # the exec's label, else the opener's
                by = {"session": sess.session_id, "call": rec.call_id}
                for last in (n == WORLD_SAVE_TRIES - 1 for n in range(WORLD_SAVE_TRIES)):
                    try:
                        head = await self.worlds.change(rec.tenant, sess.request.scope, world["id"], write=[scene],
                                                        if_version=world["version"], images=self.images, actor=actor,
                                                        by=by)
                        break
                    except RenderRefusal as refusal:   # a lost race names no paths: the same bytes are committed again
                        if last or refusal.code != "WORLD_MOVED" or refusal.details.get("paths"):
                            raise
                world = {**world, "version": head["version"]}
                stale = self._stale(sess, head["files"])
            except RenderRefusal as refusal:   # the head stays the truth: the session detaches and saves no more
                world = {**world, "detached": refusal.code}
            except Exception:  # noqa: BLE001 - a storage fault detaches too, and never loses the exec's own result
                world = {**world, "detached": "STAGING_UNAVAILABLE"}
            finally:
                sess.writing = False
            sess.rec = dc_replace(sess.rec, world=world)
            self._record_session(sess)
            if world.get("detached"):
                self._world_woken(sess)
        return {"id": world["id"], "version": world["version"],
                **({"detached": world["detached"]} if world.get("detached") else {}),
                **({"stale": stale} if stale else {})}

    def _world_rendered(self, rec: _Call) -> dict[str, Any] | None:
        """For a render the worker answered in a world's writing session (since 10 Dec 2026 a render loads the head's
        changed files by itself): the session now holds what the render brought, and the result's ``world`` names the
        head version it drew and, under ``brought``, the files it loaded first. None outside a writer, once detached,
        or when nothing was synced (a render after a restart, whose sync is unknown, names none)."""
        sess = self._sessions.get(rec.call.session_id)
        world = sess.rec.world if sess is not None else None
        if world is None or not world.get("writer") or world.get("detached") or rec.brought is None:
            return None
        if (rec.grants or {}).get("held") is not None:   # the worker wrote the files and Blender reloaded them
            sess.held = dict(rec.grants["held"])
        version, brought = rec.brought
        return {"id": world["id"], "version": version, **({"brought": brought} if brought else {})}

    def _is_world_session(self, session_id: str | None) -> bool:
        sess = self._sessions.get(session_id) if session_id else None
        return sess is not None and SESSION_FAMILIES.get(sess.request.op_family, {}).get("kind") == "world"

    def session_world_paths(self, record: SessionRecord) -> tuple[str, ...]:
        """Paths currently visible to a ``work`` session on its world, read from memory (no blocking store I/O)."""
        if SESSION_FAMILIES.get(record.op_family, {}).get("kind") != "world":
            return ()
        sess = self._sessions.get(record.session_id)
        if sess is None or sess.rec.world is None:
            return ()
        extra = getattr(sess, "known_head_paths", None)
        if extra is not None:
            return tuple(sorted(extra))
        return tuple(sorted(self._scene_holds(sess)))

    def note_world_head(self, tenant: str, scope: Any, world_id: str, files: Sequence[Mapping[str, Any]]) -> None:
        """Record the latest known file paths of a world on its open writer session (in-memory only)."""
        sess = self._world_writer(tenant, scope, world_id)
        if sess is not None and SESSION_FAMILIES.get(sess.request.op_family, {}).get("kind") == "world":
            sess.known_head_paths = {str(f["path"]) for f in files}

    async def _world_work_saved(self, rec: _Call) -> dict[str, Any] | None:
        """Commit staged outputs (and byte-identical ``ref`` outputs) of a succeeded ``work`` session call to the
        world as its next version."""
        sess = self._sessions.get(rec.call.session_id)
        world = sess.rec.world if sess is not None else None
        if world is None or not world.get("writer"):
            return None
        grants = rec.grants or {}
        if grants.get("held") is not None:
            sess.held = dict(grants.pop("held"))
        held_version = grants.pop("held_version", None)
        if held_version is not None and held_version > world["version"] and not world.get("detached"):
            world = {**world, "version": int(held_version)}
            sess.rec = dc_replace(sess.rec, world=world)
            self._record_session(sess)
        stale: dict[str, list[str]] = {}
        if not world.get("detached"):
            output_blobs = grants.get("output_blobs") or {}
            log_path = rec.result.log_path
            staged = [(output_blobs[o["path"]], o) for o in rec.result.outputs
                      if o["path"] != log_path and o["path"] in output_blobs]
            ref_rows = [o for o in rec.result.outputs
                        if o["path"] != log_path and o["path"] not in output_blobs and o.get("ref") and o.get("sha256")]
            if staged or ref_rows:
                sess.writing = True
                try:
                    if self.worlds is None:
                        raise RenderRefusal("RENDER_NOT_CONFIGURED", "this engine keeps no worlds", 503)
                    links = (await self.staging.read_links({blob: WORLD_COPY_LINK_S for blob, _ in staged})
                             if staged else {})
                    write = [{"path": row["path"], "url": links[blob][0], "sha256": row["sha256"],
                              "bytes": int(row["bytes"])} for blob, row in staged]
                    if ref_rows:
                        loop = asyncio.get_running_loop()
                        ref_links = await loop.run_in_executor(
                            None, lambda: [self.worlds.link(rec.tenant, sess.request.scope, r["sha256"],
                                                            WORLD_COPY_LINK_S) for r in ref_rows])
                        write.extend({"path": row["path"], "url": url, "sha256": row["sha256"],
                                      "bytes": int(row["bytes"])} for row, url in zip(ref_rows, ref_links))
                    actor = rec.call.actor or sess.request.actor
                    by = {"session": sess.session_id, "call": rec.call_id}
                    for last in (n == WORLD_SAVE_TRIES - 1 for n in range(WORLD_SAVE_TRIES)):
                        try:
                            head = await self.worlds.change(rec.tenant, sess.request.scope, world["id"], write=write,
                                                            if_version=world["version"], images=self.images,
                                                            actor=actor, by=by)
                            break
                        except RenderRefusal as refusal:
                            if last or refusal.code != "WORLD_MOVED" or refusal.details.get("paths"):
                                raise
                    world = {**world, "version": head["version"]}
                    committed_rows = [row for _, row in staged] + ref_rows
                    sess.held = {**self._scene_holds(sess), **{row["path"]: row["sha256"] for row in committed_rows}}
                    sess.known_head_paths = {str(f["path"]) for f in head["files"]}
                    stale = self._stale(sess, head["files"])
                except RenderRefusal as refusal:
                    world = {**world, "detached": refusal.code}
                except Exception:  # noqa: BLE001 - a storage fault detaches without losing the call's outputs
                    world = {**world, "detached": "STAGING_UNAVAILABLE"}
                finally:
                    sess.writing = False
                sess.rec = dc_replace(sess.rec, world=world)
                self._record_session(sess)
                if world.get("detached"):
                    self._world_woken(sess)
        return {"id": world["id"], "version": world["version"],
                **({"detached": world["detached"]} if world.get("detached") else {}),
                **({"stale": stale} if stale else {})}

    @staticmethod
    def _scene_holds(sess: _Session) -> dict[str, str]:
        """The world files the live session holds, path to sha256, the scene's own path left out when set: what it
        loaded, until a call brought it the world's changes (``_world_push``)."""
        scene = sess.rec.world.get("scene")
        if sess.held is not None:
            return {p: h for p, h in sess.held.items() if p != scene}
        paths = set(sess.request.world.paths)
        return {i.name: i.sha256 for i in sess.request.inputs if i.name in paths and i.name != scene}

    @staticmethod
    def _stale(sess: _Session, head_files: Sequence[Mapping[str, Any]]) -> dict[str, list[str]]:
        """What the hot session does not hold: the head's files beside the copies the session holds, the scene's own
        path left out when set. ``changed`` a different hash, ``added`` a path only the head has, ``removed`` a path
        only the session has; each list left out when empty."""
        scene, loaded = sess.rec.world.get("scene"), Dispatcher._scene_holds(sess)
        head = {f["path"]: f["sha256"] for f in head_files if f["path"] != scene}
        kinds = {"changed": sorted(p for p in loaded.keys() & head.keys() if loaded[p] != head[p]),
                 "added": sorted(head.keys() - loaded.keys()), "removed": sorted(loaded.keys() - head.keys())}
        return {kind: listed for kind, listed in kinds.items() if listed}

    async def _session_call_settled(self, rec: _Call) -> None:
        sess = self._sessions.get(rec.call.session_id)
        if sess is None or rec.parent is not None or sess.rec.busy not in (None, rec.call_id):
            return   # (the last: a world call that left the line before its turn; the running call is another)
        sess.rec = dc_replace(sess.rec, busy=None, last_call_at=iso(self.clock()))
        sess.last_activity = self.clock()
        if rec.handle is not None and rec.handle.deleted_at is not None and sess.rec.open:
            # the call's worker is the session's: a call that had to be stopped ended the session
            await self._end_session(sess, "closed", "SESSION_LOST", {"code": "SESSION_LOST",
                                                                    "message": f"{rec.call_id} ended its worker"})
        else:
            self._record_session(sess)
        sess.wake.set()
        self._next_turn(sess)

    async def close_session(self, session_id: str, *, reason: str = "closed") -> SessionRecord:
        """Ends the session now: a call still running in it is cancelled, the worker deleted. Idempotent. A session
        another gateway holds is asked to close through the store (``Leases.ask``), closed by its holder at its next
        renewal; the record answered is the one its ledger last showed."""
        sess = self._sessions.get(session_id)
        if sess is None and self.leases is not None:
            theirs = self._peer_session(session_id)
            if theirs.rec.open:
                await self._off(self.leases.ask, "session", session_id, "close")
            return theirs.rec
        if sess is None:
            raise RenderRefusal("SESSION_NOT_FOUND", f"no render session {session_id}", 404)
        if not sess.rec.open:
            return sess.rec
        if sess.rec.busy is not None:
            await self.cancel(sess.rec.busy)
        await self._end_session(sess, "closed", reason, None)
        return sess.rec

    async def _end_session(self, sess: _Session, state: str, why: str, error: dict | None) -> None:
        if not sess.rec.open:
            return
        tier = self.tiers[self.ops[sess.rec.op].tier]
        ran_on = {"tier": tier.name, "sku": sess.handle.cls if sess.handle else None}
        if sess.handle is not None:
            try:
                read = (await tier.meters(sess.handle)).to_json()
                ran_on = {key: read[key] for key in ran_on}
            except Exception:  # noqa: BLE001 - named by its class
                pass
        if sess.handle is not None and sess.handle.deleted_at is None:
            try:
                await tier.close_session(sess.handle)
            except Exception as close_error:  # noqa: BLE001 - its own auto-delete ends it
                error = error or {"code": "SESSION_LOST", "message": f"close: {type(close_error).__name__}"}
        now = self.clock()
        # it never had a machine (its host in line, or its group's admission held it): it held none
        in_line = sess.admitting or (sess.host is not None and sess.host.lined_since is not None)
        start = now if in_line else sess.started or unix_of(sess.rec.created_at) or now
        meters = {**ran_on, "held_s": round(now - start, 3)}
        if sess.host is not None:
            meters.update(memory_gib=sess.memory_gib, memory_share=round(sess.memory_gib / sess.host.budget_gib, 3),
                          memory_peak_gib=(sess.handle.data.get("memory_peak_gib") if sess.handle else None))
        waiting, sess.line = sess.line, []   # the calls waiting for their turn end with the session, unrun
        sess.rec = dc_replace(sess.rec, state=state, closed_for=why, error=error, closed_at=iso(now), busy=None,
                             meters=meters, line=(),
                             worker={**sess.rec.worker, "deleted_at": iso(sess.handle.deleted_at) if sess.handle else None})
        self._record_session(sess)
        if sess.host is not None:
            await self._leave_host(sess)
        elif sess.gpu and sess.handle is not None:
            async def free_slot() -> None:
                try:
                    while not await tier.pool_gone(sess.handle):
                        await self._pause(None, self.poll_interval_s)
                finally:
                    self._free(sess.session_id)
            self._spawn_free(free_slot())
        else:
            self._free(sess.session_id)
        sess.ready.set()
        sess.done.set()
        sess.wake.set()
        self._world_woken(sess)
        for rec in waiting:
            doc = {"code": "SESSION_CLOSED", "message": f"session {sess.session_id} ended ({why}) before this call's turn"}
            try:
                await self._settle_open_items(rec, "failed", doc)
                await self._settle(rec, "failed", doc)
            finally:
                rec.done.set()

    async def _run_session(self, sess: _Session) -> None:
        """The session's life while this gateway holds its lease (``_leased``)."""
        held = self._run_session_held(sess)
        if self.leases is not None:
            await self._leased("session", sess.session_id, lambda: not sess.rec.open, held,
                               key=self._session_key(sess.tenant, sess.request),
                               refuse=lambda error: self._end_session(sess, "failed", "conflict", error),
                               elsewhere=lambda: self._session_settled_elsewhere(sess),
                               asked=lambda what: self.close_session(sess.session_id))
        else:
            try:
                await held
            except LedgerFenced:
                return

    async def _run_session_held(self, sess: _Session) -> None:
        """Open the worker, wait for the scene to load, then hold it until close, idle or the hard maximum."""
        spec = self.ops[sess.rec.op]
        tier = self.tiers[spec.tier]
        try:
            tenant = self._tenant(sess.tenant)
            if sess.admitting and not await self._admit(sess):
                return   # closed while its group held it, or its admission ended it
            if sess.handle is None and sess.host is not None and not await self._wait_for_host(sess):
                return   # closed in line, or its line's hour ran out (which ended it)
            opened = sess.started or unix_of(sess.rec.created_at) or self.clock()
            if sess.handle is None:
                request = sess.request
                signed, minted = await self._signed_inputs(tenant.name, request.inputs, (), request.scope,
                                                           request.world, sess.rec.max_s + LINK_MARGIN_S)
                inputs = await self._stage(tenant, signed, minted, sess.rec.max_s + LINK_MARGIN_S,
                                           scope=sess.session_id, deadline_s=SESSION_LOAD_S,
                                           caller_scope=request.scope)
                if not sess.rec.open:   # closed while its inputs were staged: no worker is made for it
                    return
                hosts = self._hosts(tenant, spec)
                image_id = sess.rec.image_id or self.images.get(spec.image)
                sess.offer = await self._snapshot_offer(sess, image_id)
                worker = self._scoped(tier.session_spec(spec, sess.session_id, tenant=tenant.name, tag=sess.rec.tag,
                                                        image_id=image_id, hosts=hosts), upload_scope(request.scope))
                doc = WorkerSession(session_id=sess.session_id, op_family=sess.rec.op_family, op=sess.rec.op,
                                    compute=sess.rec.compute, inputs=tuple(inputs), idle_s=sess.rec.idle_s,
                                    max_s=sess.rec.max_s, deadline_unix=int(opened + sess.rec.max_s),
                                    created_at=opened,
                                    egress_expected=egress_triple(hosts) if tier.egress_wall else None)
                if sess.host is None:   # a GPU session: its own node
                    sess.handle = await tier.open_session(worker, self._session_json(sess, doc), sess.session_id)
                else:
                    sess.handle = await self._open_slot(sess, worker, doc)
                    if sess.handle is None:   # closed while its host was made: no slot is started for it
                        return
                if not sess.rec.open:   # closed while its worker was made: that worker is ended, never left to idle
                    try:
                        await tier.close_session(sess.handle)
                    except Exception:  # noqa: BLE001 - its own idle timer and auto-delete end it
                        pass
                    await self._leave_host(sess)
                    return
                placed = {} if sess.host is None else {
                    "host": sess.host.name, "slot": {"index": sess.slot, "memory_gib": sess.memory_gib}}
                sess.rec = dc_replace(sess.rec, worker={"kind": sess.handle.tier, "name": sess.handle.worker,
                                                       "sandbox_id": sess.handle.ref, "image_id": sess.handle.image_id,
                                                       "class": sess.handle.cls,
                                                       "created_at": iso(sess.handle.created_at), **placed},
                                     egress=dict(sess.handle.egress))
                self._record_session(sess)
            while sess.rec.state == "starting":
                state = await self._session_state(tier, sess.handle)
                if not sess.rec.open:   # closed while its state was read: a late "ready" never opens it again
                    return
                kind = (state or {}).get("state")
                if kind == "ready":
                    sess.rec = dc_replace(sess.rec, state="ready", ready_at=iso(self.clock()),
                                         load={k: v for k, v in state.items() if k != "state"})
                    sess.last_activity = self.clock()
                    self._record_session(sess)
                    sess.ready.set()
                    break
                if kind in ("failed", "ended", "lost"):
                    error = (state or {}).get("error") or {"code": "SESSION_LOAD_FAILED",
                                                          "message": f"the session worker {kind} before it loaded"}
                    await self._end_session(sess, "failed", "load", dict(error))
                    return
                load_s = SESSION_LOAD_S + int(tier.lead_s)
                if self.clock() - opened >= load_s:
                    await self._end_session(sess, "failed", "load", {"code": "SESSION_LOAD_FAILED",
                                                                     "message": f"no scene loaded in {load_s} s"})
                    return
                await self._pause(sess, self.poll_interval_s)
            while sess.rec.open:
                now = self.clock()
                if now >= opened + sess.rec.max_s:
                    if sess.rec.busy is not None:
                        await self.cancel(sess.rec.busy)
                    await self._end_session(sess, "closed", "max_s", None)
                    return
                if sess.rec.busy is None and now - (sess.last_activity or now) >= sess.rec.idle_s:
                    await self._end_session(sess, "closed", "idle", None)
                    return
                if sess.rec.busy is None:
                    state = await self._session_state(tier, sess.handle)
                    self._snapshot_taken(sess, state)
                    if sess.host is not None:   # an unanswered read of a ready slot keeps new slots off its host
                        (sess.host.quiet.add if state is None else sess.host.quiet.discard)(sess.session_id)
                        if (state or {}).get("state") == "lost":
                            await self._lose_host(sess.host)
                            return
                    if (state or {}).get("state") in ("ended", "lost", "failed"):
                        await self._end_session(sess, "closed", "SESSION_LOST", (state or {}).get("error") or
                                                {"code": "SESSION_LOST", "message": "the session worker ended"})
                        return
                await self._pause(sess, self.poll_interval_s)
        except LedgerFenced:
            raise
        except RenderRefusal as refusal:
            await self._end_session(sess, "failed", "open", refusal.doc() if refusal.code in (
                "WORKER_CREATE_FAILED", "EGRESS_POLICY_UNVERIFIED", "INPUT_UNREADABLE", "INPUT_COPY_FAILED",
                "RENDER_CAPACITY_FULL")   # Azure had no room for its machine (``CreateRefused``): open it again later
                else {"code": "SESSION_LOAD_FAILED", "message": f"{refusal.code}: {refusal.message}"})
        except Exception as error:  # noqa: BLE001 - a bug ends the session so nothing holds a worker forever
            await self._end_session(sess, "failed", "open", {"code": "SESSION_LOST",
                                                             "message": f"{type(error).__name__}: {str(error)[:200]}"})
        finally:
            sess.done.set()

    # -- restart ------------------------------------------------------------------------------------------------

    def resume(self) -> dict[str, int]:
        """Fold the ledger after a restart: terminal calls keep their keys; every open call and session holds its
        capacity again; queued calls are dispatched, and a call that was waiting in line goes back in line in its
        place (its arrival and the time it joined, so ``LINE_MAX_S`` counts from its accept); running calls inside their wall are polled again (re-submitted
        first when no handle was recorded, which the tier's replay-safe start answers without a second worker);
        running calls past their wall have their result read once; open sessions are closed (the scene they held is
        a cache, and their worker is deleted). Then every render worker that no open call, session or hold names,
        and that is older than this restart, is deleted."""
        folded = self.ledger.load(shape=finished_row)   # a finished call arrives without its running-only fields
        counts = {"terminal": 0, "queued": 0, "running": 0, "settled": 0, "sessions_closed": 0}
        rows = folded["render_call"]
        recs: dict[str, _Call] = {}
        for call_id, row in rows.items():
            try:
                recs[call_id] = self._from_row(row)
            except (KeyError, TypeError, ValueError, RenderRefusal):
                continue
        for rec in recs.values():
            if rec.internal and not rec.result.terminal:
                # a world save the restart cut short is never run again: its session is closed below, and its exec,
                # resumed, makes its save again or detaches (module docstring, Worlds in sessions)
                rec.result = _replace(rec.result, state="failed", error={
                    "code": "UNKNOWN_OUTCOME", "message": "the engine restarted during this world save"})
                self.ledger.append(self._call_row(rec))
            if rec.parent is not None and rec.parent in recs and not rec.internal:
                parent = recs[rec.parent]
                if rec.joins:
                    parent.joiner = rec.call_id
                elif rec.call_id not in parent.children:
                    parent.children.append(rec.call_id)
        self._seq = max([self._seq, *(rec.seq for rec in recs.values())])
        for rec in sorted(recs.values(), key=lambda rec: str(rec.result.finished_at or "")):
            self._note_work(rec)
            if rec.result.terminal:
                self._note_script(rec)
        for rec in recs.values():
            rec.children.sort(key=lambda c: recs[c].index if c in recs else 0)
            self._calls.setdefault(rec.call_id, rec)
            if rec.parent is None and not rec.result.terminal:
                self._open[rec.call_id] = rec
        on_box: dict[str, list[_Session]] = {}
        for row in folded["render_session"].values():
            try:
                sess = self._session_from_row(row)
            except (KeyError, TypeError, ValueError, RenderRefusal):
                continue
            self._sessions[sess.session_id] = sess
            self._session_keys[self._session_key(sess.tenant, sess.request)] = sess.session_id
            if sess.rec.open:
                counts["sessions_closed"] += 1
                if sess.gpu:
                    self._hold(sess.session_id, sess.rec.priority, sess.tenant, 1, True)
                if sess.gpu or sess.handle is None:
                    self._spawn(sess, self._end_session(sess, "closed", "restart", None))
                else:
                    on_box.setdefault(sess.handle.ref, []).append(sess)
            else:
                sess.done.set()
        for rec in recs.values():
            if rec.parent is None:
                self._keys[self._call_key(rec)] = rec.call_id
        for group in on_box.values():   # one unit per machine until its delete answers (never a slot end)
            first = group[0]
            self._hold(first.handle.worker, first.rec.priority, first.tenant, 1, False)
            self._spawn_free(self._restart_delete(group))
        for rec in recs.values():
            spec = self.ops.get(rec.call.op)
            if (not rec.result.terminal and rec.handle is not None and spec is not None and not spec.one_use
                    and not rec.call.session_id):
                # the warm set is memory only: the open tree call's worker is adopted as busy, so its settle keeps it
                # warm or deletes it, and nothing leaves it running untracked
                h = rec.handle
                self._warm[h.worker] = _Warm(name=h.worker, tenant=rec.tenant, image_id=h.image_id, cls=h.cls,
                                             sandbox_id=h.ref, handle=h.to_json(), tier=spec.tier, busy=rec.call_id,
                                             tag=rec.call.tag, **self._made_as(spec))
        for rec in recs.values():
            self._adopt_machine(rec, folded["worker"])
        deleted = {name for name, row in folded["worker"].items() if row.get("deleted_at") is not None}
        placed = {rec.call_id: self._placed(rec) for rec in recs.values() if not rec.result.terminal}
        self._resumed_open = {
            rec.call_id for rec in recs.values()
            if (rec.parent is None and not rec.result.terminal and not rec.gpu
                and not rec.call.session_id and rec.result.state == "running" and not rec.lined)
        }
        self._gone_check = self._spawn_free(self._settle_gone(placed, deleted))
        for rec in recs.values():
            if rec.parent is not None:
                if rec.result.terminal:
                    rec.done.set()
                continue
            if rec.result.terminal:
                rec.done.set()
                counts["terminal"] += 1
                continue
            counts[self._start_resumed(rec)] += 1
        evicted = self.evict()
        counts["forgotten"] = evicted["calls"] + evicted["sessions"]
        counts["ledger_rows_dropped"] = self.ledger.compact(self._retained(folded), shape=finished_row)
        if self.peers is not None:
            self._spawn_free(self._peer_watch())
        self._spawn_free(self._sweep({"purpose": "render"}, older_than=self.clock() - RESUME_SWEEP_GRACE_S))
        return counts

    def _placed(self, rec: _Call) -> tuple[str | None, str | None]:
        """The machine a call or item was put on, as the ledger read back: ``(name, sandbox id)``."""
        if rec.handle is not None:
            return rec.handle.worker, rec.handle.ref
        return rec.machine, rec.machine_ref

    async def _settle_gone(self, placed: Mapping[str, tuple[str | None, str | None]], deleted: set[str]) -> int:
        """After a restart, each open top-level call whose every open part sits on a machine that is gone: its
        machine's worker row says it was deleted, or the tier's listing of render machines lacks its sandbox id
        (another instance's sweep may delete it and write nothing, as on 10 Dec 2026, when two Cloud Run instances
        overlapped). Also auto-settles handleless pre-restart ``WORKER_STARTING`` calls older than ``DEAD_AFTER_S``
        when no live cloud VM carries the call or its items, so orphaned pre-restart calls never leak capacity slots or
        block deploy drains. When every gone-machine part can run a next attempt (``_retakes``) each is marked to be
        taken over by its resumed run (module docstring, Takeover); a call that only rode the gone machine and had not
        started there starts elsewhere; otherwise the call settles ``WORKER_LOST``, its open items with it. A call with a live machine, one that exited, one on a GPU Batch pool or in a session, and
        one whose machine changed since the ledger was read are left to run; an unread listing settles only what the
        ledger proves. Returns how many calls settled."""
        listed: set[str] | None = None
        listed_calls: set[str] | None = None
        listed_names: set[str] | None = None
        tier = self.tiers.get("aca")
        if tier is not None:
            try:
                boxes = await tier.list_workers({"purpose": "render"})
                listed = {box["sandbox_id"] for box in boxes}
                listed_calls = {
                    str(lbls["call"])
                    for box in boxes
                    for lbls in (box.get("labels"),)
                    if isinstance(lbls, Mapping) and lbls.get("call")
                }
                listed_names = {str(box["name"]) for box in boxes if box.get("name")}
            except Exception:  # noqa: BLE001 - an unread listing proves nothing gone
                listed, listed_calls, listed_names = None, None, None

        def gone(part: _Call) -> str | None:
            was = placed.get(part.call_id)
            if was is None or was != self._placed(part) or was == (None, None):
                return None
            if part.handle is not None and "exit_code" in part.handle.data:
                return None
            name, ref = was
            if name in deleted:
                return "machine deleted before the restart"
            if listed is not None and ref is not None and ref not in listed:
                return "machine not listed at the restart"
            return None

        now = self.clock()

        def stale_zombie_age(rec: _Call, parts: list[_Call], part_why: Mapping[str, str | None]) -> float | None:
            """Age (seconds) of a pre-restart dead call or multi-item batch older than ``DEAD_AFTER_S`` with zero
            live cloud VMs, or None when fresh, live-VM-backed, mutated since ledger load, or listing unread.

            Covers both pure handleless ``WORKER_STARTING`` calls and multi-item batches stuck in
            ``RENDER_MACHINES_BUSY`` with any mix of proven-gone handles (``part_why[c]``) and handleless
            ``running``/``queued`` children.
            """
            if rec.result.state != "running" or rec.lined or rec.result.exit_code is not None:
                return None
            if rec.side:   # started in the side pool: its resumed run goes on on the usual machines, however old it is
                return None
            if tier is not None and (listed is None or listed_calls is None or listed_names is None):
                return None   # unread listing: never settle a stale call/batch without verifying no live VM owns it
            if rec.handle is not None and not gone(rec):
                return None
            started = unix_of(rec.result.started_at) or rec.dispatched_at
            if started is None:
                times = [t for p in parts for t in (unix_of(p.result.started_at), p.dispatched_at) if t is not None]
                started = min(times) if times else unix_of(rec.result.created_at)
            if started is None:
                return None
            age = now - started
            if age <= DEAD_AFTER_S:
                return None
            ours = {rec.call_id, *(c for c in rec.children)}
            if listed_calls is not None and (ours & listed_calls):
                return None
            refs: set[str] = set()
            names: set[str] = set()
            for item in (rec, *parts):
                if item.handle is not None:
                    refs.add(item.handle.ref)
                    names.add(item.handle.worker)
                if item.machine_ref:
                    refs.add(item.machine_ref)
                if item.machine:
                    names.add(item.machine)
                wdoc = item.result.worker if isinstance(item.result.worker, Mapping) else {}
                if wdoc.get("sandbox_id"):
                    refs.add(str(wdoc["sandbox_id"]))
                if wdoc.get("name"):
                    names.add(str(wdoc["name"]))
            if listed is not None and (refs & listed):
                return None
            if listed_names is not None and (names & listed_names):
                return None
            for part in parts:
                if part.result.exit_code is not None:
                    return None
                if part.handle is not None and "exit_code" in part.handle.data:
                    return None
                if placed.get(part.call_id) != self._placed(part):
                    return None
                if (part.handle is not None or part.machine_ref is not None) and not part_why.get(part.call_id):
                    return None
            return age

        settled = 0
        for rec in list(self._open.values()):
            if rec.result.terminal or rec.gpu or rec.call.session_id or rec.call_id not in placed:
                continue
            parts = [self._calls[c] for c in rec.children if c in self._calls and not self._calls[c].result.terminal]
            check_parts = parts or [rec]
            why = {part.call_id: gone(part) for part in check_parts}
            if all(why.values()):
                if all(self._retakes(part) for part in check_parts):
                    self._gone_over.update(why)
                    continue
                if not rec.children and rec.handle is None and not rec.units and not rec.cancel_requested:
                    # it sat on another call's machine and its start had not answered: nothing of it can still run, so
                    # it takes a seat or a unit elsewhere, as when a machine is gone without a restart
                    warm = self._warm.get(rec.machine) if rec.machine else None
                    if warm is not None:
                        self._retire_machine(warm)
                    rec.machine = rec.machine_ref = None
                    continue
                doc = {"code": "WORKER_LOST", "message": "the worker's machine was gone when the gateway restarted"}
            else:
                stale_age = stale_zombie_age(rec, check_parts, why)
                if stale_age is None:
                    continue
                doc = {"code": "WORKER_LOST",
                       "message": f"the call had no live worker {int(stale_age)} s after starting when the gateway restarted"}
            task = rec.task
            if task is not None and not task.done() and task is not asyncio.current_task():
                task.cancel()   # its run was waiting on the gone/missing machine; nothing else will end it
                await asyncio.gather(task, return_exceptions=True)
            await self._settle_open_items(rec, "failed", doc)
            await self._settle(rec, "failed", doc)
            for warm in self._call_machines(rec):
                self._retire_machine(warm)
            settled += 1
        return settled

    def _retakes(self, part: _Call) -> bool:
        """Whether a call or item a restart found on a gone machine can be taken over by its resumed run: it was
        running with its handle recorded (so ``_continue`` runs it), its wall has not passed, and it may run a next
        attempt under the lost rule (no cancel asked, no slots of its own, no session, fewer than ``MAX_ATTEMPTS``)."""
        # an attempt in the side pool goes on on the usual machines however late the restart came
        past = not part.side and part.wall_deadline is not None and self.clock() >= part.wall_deadline + WALL_GRACE_S
        return (part.result.state == "running" and part.handle is not None and part.worker_call is not None
                and not part.lined and not past and not part.cancel_requested and part.call.slots is None
                and not part.call.session_id and part.attempt < MAX_ATTEMPTS + self._side_attempts(part))

    def _start_resumed(self, rec: _Call) -> str:
        """An open top-level call read back from a ledger (this engine's after a restart, or a lapsed gateway's it
        adopted) holds its units again and runs: back in line in its place, polled again inside its wall, or read once
        past it. Returns which of ``resume``'s counts it is."""
        if rec.units:
            self._hold(rec.call_id, rec.call.priority, rec.tenant, rec.units, rec.gpu)
        if rec.lined:
            self._spawn(rec, self._run(rec))   # back in line, in its place
            return "queued"
        if rec.children:
            self._spawn(rec, self._run(rec))
            return "running"
        if rec.result.state == "queued" or rec.worker_call is None:
            self._spawn(rec, self._run(rec))
            return "queued"
        if rec.wall_deadline is not None and self.clock() >= rec.wall_deadline + WALL_GRACE_S:
            self._spawn(rec, self._run(rec, past_wall=True))
            return "settled"
        self._spawn(rec, self._run(rec, resumed=True))
        return "running"

    async def _restart_delete(self, group: Sequence[_Session]) -> None:
        """The open sessions of one machine after a restart: the machine deleted by its sandbox id, then each session
        closed and the machine's unit freed."""
        first = group[0]
        try:
            await self.tiers[self.ops[first.rec.op].tier].delete(first.handle)
        except Exception:  # noqa: BLE001 - the sweep, or its own auto-delete, removes it
            pass
        try:
            for sess in group:
                if first.handle.deleted_at is not None:
                    sess.handle.deleted_at = sess.handle.deleted_at or first.handle.deleted_at
                await self._end_session(sess, "closed", "restart", None)
        finally:
            self._free(first.handle.worker)

    def _adopt_machine(self, rec: _Call, workers: Mapping[str, Mapping[str, Any]]) -> None:
        """After a restart, an open shared call's machine (by its handle, else by the machine its row names) is held
        again by its call, with the call on it, so its settle releases it and nothing runs untracked; an open call
        with items counts the machines it had asked for, so a new one gets a new name. A machine the row names with no
        sandbox id was still being made: the call's start finds it by name (``sandbox.open_sandbox``)."""
        spec = self.ops.get(rec.call.op)
        if rec.result.terminal or spec is None or not self._shares(rec):
            return
        if rec.children:
            prefix = f"{spec.worker_name(rec.call_id)}-m"
            made = [int(name[len(prefix):]) for name in workers if name.startswith(prefix) and name[len(prefix):].isdigit()]
            rec.machines_made = max([rec.machines_made, *made])
            return
        name = rec.handle.worker if rec.handle is not None else rec.machine
        ref = rec.handle.ref if rec.handle is not None else rec.machine_ref
        if name is None:
            return
        if ref is None and rec.parent is None and not name.startswith(spec.worker_name(rec.call_id)):
            # it sat down on a machine another call was still making, so its own row has no id. The machine's row says
            # whether it came up: then the call's work may run there, and it goes back. Else that call may make it again
            # under the same name, and this one takes a seat on it, or a unit, like any other
            machine = workers.get(name) or {}
            if not machine.get("sandbox_id") or machine.get("deleted_at") is not None:
                rec.machine = None
                return
            ref = rec.machine_ref = machine["sandbox_id"]
        rec.machine = name
        if ref is None:
            return
        warm = self._warm.get(name)
        if warm is None:
            handle = (rec.handle.to_json() if rec.handle is not None else TierHandle(
                tier=spec.tier, call_id=name, attempt=1, tenant=rec.tenant, tag=self._scope(rec.call), op=spec.name,
                worker=name, cls=spec.cls, image_id=self._image(rec.call, spec), one_use=False, ref=ref,
                data={"shared": True}).to_json())
            warm = self._warm[name] = _Warm(name=name, tenant=rec.tenant, image_id=handle.get("image_id"), cls=spec.cls,
                                            sandbox_id=ref, handle=handle, tier=spec.tier, busy=rec.parent or rec.call_id,
                                            tag=self._scope(rec.call), shared=True, seats=spec.seats,
                                            **self._made_as(spec))
        if rec.handle is not None:
            self._note_placed(warm, rec.handle)
        self._add_rider(warm, rec, spec)
        if rec.units:
            warm.busy = rec.call_id   # of the plain calls on one machine, the one holding its unit holds the machine

    def _retained(self, folded: Mapping[str, Mapping[str, Mapping[str, Any]]]) -> dict[str, set[str]]:
        """What the ledger keeps after a restart: every call and session the engine still holds, and every worker or
        job not deleted, or deleted inside ``RETAIN_S``."""
        cutoff = self.clock() - RETAIN_S
        keep = {"render_call": set(self._calls), "render_session": set(self._sessions)}
        for kind in ("worker", "batch_job"):
            keep[kind] = {key for key, row in folded.get(kind, {}).items()
                          if (row.get("deleted_at") is None and row.get("ended_at") is None)
                          or (row.get("at") or 0) >= cutoff}
        return keep

    async def _sweep(self, labels: Mapping[str, str], *, older_than: float | None = None,
                     skip: set[str] = frozenset()) -> list[str]:
        """The engine's one hygiene sweep: delete every ACA render box with these labels that no open call, session or
        hold names (and, with ``older_than``, made before then), and return the names deleted. Only the ACA tier lists
        boxes; a Batch job ends with its call. An unread listing deletes nothing."""
        tier = self.tiers.get("aca")
        if tier is None:
            return []
        if self.peers is not None and not await self._peer_refresh():
            return []   # the other gateways' machines are read fresh first; unread, none is deleted
        try:
            found = await tier.list_workers(dict(labels))
        except Exception:  # noqa: BLE001
            return []
        named, deleted = self._named_workers() | set(skip), []
        for box in found:
            made = box.get("created_at")
            if box["name"] in named or (older_than is not None and (made is None or made > older_than)):
                continue
            try:
                await tier.delete_sandbox(box["sandbox_id"])
            except Exception:  # noqa: BLE001 - the next sweep, or its own auto-delete, removes it
                continue
            deleted.append(box["name"])
        return deleted

    # -- the ledger rows ----------------------------------------------------------------------------------------

    def _record(self, rec: _Call, *, first: bool = False, with_grants: bool = False) -> None:
        self.ledger.append(self._call_row(rec, first=first, with_grants=with_grants))

    @staticmethod
    def _thin(rec: _Call) -> None:
        """A finished call in memory as ``finished_row`` leaves it on the ledger."""
        rec.worker_call = None
        rec.grants = finished_grants(rec.grants)
        worker = finished_worker(rec.result.worker)
        if worker is not rec.result.worker:
            rec.result = _replace(rec.result, worker=worker)

    def _call_row(self, rec: _Call, *, first: bool = False, with_grants: bool = False) -> dict[str, Any]:
        result = rec.result.to_json()
        if rec.result.terminal and "worker" in result:   # the copied image report stays in memory, never on the ledger
            result["worker"] = finished_worker(result["worker"])
        result.pop("run_record", None)   # up to 48 KB a call: render_job shows it from memory, the ledger never keeps it
        row: dict[str, Any] = {"kind": "render_call", "call_id": rec.call_id, "result": result,
                               "attempt": rec.attempt, "handle": None if rec.handle is None else rec.handle.to_json(),
                               "dispatched_at": rec.dispatched_at}
        if rec.parent is None:   # the line (module docstring, Admission): a restart puts a queued call back in its place
            row["line"] = {"since": rec.line_since} if rec.lined else None
        # Azure full: since when an item or a shared call has been refused, so a restart keeps its ``LINE_MAX_S``
        row["full_since"] = rec.full_since
        row["side"] = rec.side or None
        if rec.held:   # why it stood in line for a unit, seconds by reason (module docstring, Why a call waited)
            row["held"] = dict(rec.held)
        row["machine"] = None   # said, since a field left out keeps its old value and a restart would send it back there
        if rec.machine is not None:   # a shared op's machine, so a restart sends the call nowhere else
            machine = self._warm.get(rec.machine)
            if machine is not None:   # None while it still starts: never the id of the machine the call was on before
                rec.machine_ref = machine.sandbox_id
            row["machine"] = {"name": rec.machine, "sandbox_id": rec.machine_ref}
        if first:
            row.update(tenant=rec.tenant, scope=rec.scope, request=rec.call.to_json(), parent=rec.parent,
                       index=rec.index, units=rec.units, gpu=rec.gpu, seq=rec.seq)
            if rec.joins:
                row["joins"] = True
            if rec.internal:
                row["internal"] = rec.internal
        if with_grants:
            row.update(grants=rec.grants, worker_call=rec.worker_call)
        return row

    def _record_worker(self, rec: _Call) -> None:
        row = self._worker_row(rec)
        if row is not None:
            self.ledger.append(row)

    def _record_batch_job(self, rec: _Call) -> None:
        row = self._job_row(rec)
        if row is not None:
            self.ledger.append(row)

    def _worker_row(self, rec: _Call) -> dict[str, Any] | None:
        """The call's worker as the ledger keeps it, with its ``usage`` once a one-use worker is deleted (a kept one's
        usage is written when the engine deletes it, ``_delete_warm``)."""
        if rec.handle is None or rec.handle.tier == "batch":
            return None
        row: dict[str, Any] = {"kind": "worker", **rec.handle.worker_record()}
        if rec.handle.one_use:
            usage = self._usage_row(rec.handle, rec.result.meters.get("cpu_s"), rec.handle.cls)
            if usage is not None:
                row["usage"] = usage
        return row

    @staticmethod
    def _job_row(rec: _Call) -> dict[str, Any] | None:
        if rec.handle is None or rec.handle.tier != "batch":
            return None
        return {"kind": "batch_job", **batch_job_record(rec.handle)}

    def _record_session(self, sess: _Session, *, first: bool = False) -> None:
        row: dict[str, Any] = {"kind": "render_session", "session_id": sess.session_id, "record": sess.rec.to_json(),
                               "handle": None if sess.handle is None else sess.handle.to_json()}
        if first:
            row.update(tenant=sess.tenant, request=sess.request.to_json(), gpu=sess.gpu)
        self.ledger.append(row)

    def _from_row(self, row: Mapping[str, Any]) -> _Call:
        # a row whose scope cannot be read raises, so the restart skips it: its call is found in no scope, never default
        rec = _Call(call=RenderCall.from_json(row["request"]), tenant=row["tenant"], scope=upload_scope(row["scope"]),
                    result=RenderResult.from_json(row["result"]), parent=row.get("parent"),
                    index=row.get("index"), units=int(row.get("units") or 0), gpu=bool(row.get("gpu")),
                    joins=bool(row.get("joins")), internal=row.get("internal"),
                    attempt=int(row.get("attempt") or 1), grants=row.get("grants"), worker_call=row.get("worker_call"),
                    dispatched_at=row.get("dispatched_at"))
        if rec.internal and rec.result.internal is None:   # a row written before the record carried the mark
            rec.result = _replace(rec.result, internal=rec.internal)
        if row.get("handle"):
            rec.handle = TierHandle.from_json(row["handle"])
        machine = row.get("machine") or {}
        rec.machine, rec.machine_ref = machine.get("name"), machine.get("sandbox_id")
        line = row.get("line")
        rec.seq = int(row.get("seq") or 0)
        if isinstance(line, Mapping) and not rec.result.terminal and rec.parent is None:
            rec.lined, rec.line_since = True, float(line.get("since") or self.clock())
        if row.get("full_since") is not None and not rec.result.terminal:
            rec.full_since = float(row["full_since"])
        rec.side = bool(row.get("side")) and not rec.result.terminal
        return rec

    def _session_from_row(self, row: Mapping[str, Any]) -> _Session:
        record = SessionRecord.from_json(row["record"])
        sess = _Session(request=SessionOpen.from_json(row["request"], record.op), tenant=row["tenant"], rec=record,
                        gpu=bool(row.get("gpu")))
        if row.get("handle"):
            sess.handle = TierHandle.from_json(row["handle"])
        return sess
