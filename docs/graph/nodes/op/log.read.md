# log.read

Render Box operation · `op:log.read`

Reads a recorded robot log into one table of numbers a topic, for physics.fit, measure.replay and charts.

- Source: ops.py (OPS['log.read'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: log.read, 读取机器人日志包

## Guidance

Reads a recorded robot log into one table of numbers a topic, for physics.fit, measure.replay and charts. log is an MCAP file (messages encoded json, ros1 or cdr with their ros1msg or ros2msg schema; chunks plain, zstd or lz4), a ROS 1 bag (format 2.0, chunks plain or bz2) or a PX4 ULog. Each message is decoded from the definition the file carries; numeric fields are flattened by dotted name (pose.position.x, position[3]) and text fields are listed as dropped. topics keeps only the named topics; max_messages (default 2,000,000) bounds the call. Writes out/series/<topic>.csv (t in seconds of log time, then the fields), out/topics.json (type, encoding, messages, first and last time, mean rate, fields, dropped) and out/report.json with output_hash. A ROS 2 .db3 bag is refused: convert it to MCAP first. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for robot logs (MCAP, bag) into tables. Not for writing logs: use log.write.

## Choice

- Best for: robot logs (MCAP, bag) into tables
- Not for: writing logs
- Instead: `log.write`
- Costs: cpu on cpu, start 45.0 s, 3.0 s per call (estimate)
- Limits: db3 bag is refused; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['log.read'] guidance
- Evidence (costs, estimate): design estimate, not a live call: pure-Python decoding reads about 100,000 small messages a second on one core and a call of a few minutes of a robot's log is t
- Evidence (limits, row): ops.py OPS['log.read'] params and guidance
- Evidence (instead, row): ops.py OPS['log.write'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row log.read: writes out/topics.json

## Linked from

- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MCAP file format specification](https://mcap.dev/spec) · Reviewed 2026-12-14 · log.read walks the record opcodes (header, schema, channel, message, chunk, data end) and decodes each message by its channel's encoding.
  **Limit** · Only plain, zstd and lz4 chunks are read; the summary section and indexes are not used, so a file is read from start to end.
- [ROS bag format 2.0](https://wiki.ros.org/Bags/Format/2.0) · Reviewed 2026-12-14 · log.read reads the bag header, chunk, connection and message data records and decodes messages from the connection's message definition.
  **Limit** · Chunks compressed with lz4 are refused; index records are skipped.
- [PX4 ULog file format](https://docs.px4.io/main/en/dev_log/ulog_file_format.html) · Reviewed 2026-12-14 · log.read reads the format, subscription and data messages and times each message by its own timestamp field.
  **Limit** · Parameters, logged strings and dropout markers are not written to the tables.
