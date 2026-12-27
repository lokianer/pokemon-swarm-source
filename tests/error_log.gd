class_name ErrorLog
extends Logger
## Collects every error and warning of the engine, so that a run with any of them does not count as passed.

var found: PackedStringArray = []

var _lock: Mutex = Mutex.new()


func _log_error(_function: String, file: String, line: int, code: String, rationale: String, _editor_notify: bool, _error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
	_lock.lock()
	found.append("%s (%s:%d)" % [rationale if rationale else code, file, line])
	_lock.unlock()
