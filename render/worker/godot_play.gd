# interactive.play's Godot driver (worker/play.py's docstring). Godot 4 runs it as the main loop:
#   godot --headless --path <project> --fixed-fps <fps> --script godot_play.gd     (RENDER_PLAY_JOB names the job)
# It loads the project's main scene, presses the job's actions on their ticks (or seeded random actions from the input
# map every hold_ticks), and writes one JSON line a physics tick to the job's log: {tick, hash, input, state?}. The
# "input" is true when an action was sent or is held. The state is get_state() of the first node in group "render_state", else every 2D and 3D node's global position.
# The state of tick t is read at the start of tick t + 1, after every node's _physics_process of tick t has run.
extends SceneTree

const MAX_STATE_CHARS := 16384

var job: Dictionary = {}
var log_file: FileAccess
var tick := 0
var ticks := 600
var rng := RandomNumberGenerator.new()
var actions: Array[String] = []
var by_tick := {}
var held := ""
var input_now := false
var down := {}
var game: Node


func _initialize() -> void:
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("RENDER_PLAY_JOB")))
	if typeof(parsed) != TYPE_DICTIONARY:
		printerr("render_play: no job")
		quit(2)
		return
	job = parsed
	ticks = int(job.get("ticks", 600))
	rng.seed = int(job.get("seed", 0))
	seed(int(job.get("seed", 0)))
	log_file = FileAccess.open(String(job["log"]), FileAccess.WRITE)
	for row in job.get("inputs", []):
		var t := int(row["tick"])
		if not by_tick.has(t):
			by_tick[t] = []
		by_tick[t].append(row)
	for a in InputMap.get_actions():
		if not String(a).begins_with("ui_"):
			actions.append(String(a))
	if actions.is_empty():
		for a in InputMap.get_actions():
			actions.append(String(a))
	actions.sort()
	var main_path := String(ProjectSettings.get_setting("application/run/main_scene", ""))
	var packed = load(main_path) if main_path != "" else null
	if packed == null:
		_write({"tick": 0, "hash": "", "error": "the project names no main scene that loads: %s" % main_path})
		log_file.close()
		quit(3)
		return
	game = packed.instantiate()
	root.add_child.call_deferred(game)
	physics_frame.connect(_on_physics_frame)


func _press(action: String, is_down: bool) -> void:
	if not InputMap.has_action(action):
		return
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = is_down
	ev.strength = 1.0 if is_down else 0.0
	Input.parse_input_event(ev)
	if is_down:
		Input.action_press(action)
		down[action] = true
	else:
		Input.action_release(action)
		down.erase(action)
	input_now = true


func _on_physics_frame() -> void:
	if tick > 0:
		_record(tick - 1)
	if tick >= ticks:
		log_file.close()
		quit(0)
		return
	input_now = false
	if String(job.get("policy", "script")) == "random":
		if tick % int(job.get("hold_ticks", 12)) == 0 and not actions.is_empty():
			if held != "":
				_press(held, false)
			held = actions[rng.randi_range(0, actions.size() - 1)]
			_press(held, true)
	else:
		for row in by_tick.get(tick, []):
			_press(String(row["action"]), bool(row.get("down", true)))
	input_now = input_now or not down.is_empty()
	tick += 1


func _state() -> Variant:
	var node := get_first_node_in_group("render_state")
	if node != null and node.has_method("get_state"):
		return node.get_state()
	var rows := {}
	for n in root.find_children("*", "", true, false):
		if n is Node2D:
			var p: Vector2 = n.global_position
			rows[str(n.get_path())] = [snappedf(p.x, 0.001), snappedf(p.y, 0.001)]
		elif n is Node3D:
			var q: Vector3 = n.global_position
			rows[str(n.get_path())] = [snappedf(q.x, 0.001), snappedf(q.y, 0.001), snappedf(q.z, 0.001)]
	return rows


func _record(t: int) -> void:
	var state = _state()
	var text := JSON.stringify(state, "", true)
	var row := {"tick": t, "hash": text.sha256_text(), "input": input_now}
	if text.length() <= MAX_STATE_CHARS:
		row["state"] = state
	_write(row)


func _write(row: Dictionary) -> void:
	log_file.store_line(JSON.stringify(row, "", true))
