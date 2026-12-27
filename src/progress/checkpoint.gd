class_name Checkpoint
extends RefCounted
## The running round in a small file of its own, so that it still counts if the app is closed.
## The file is written in the background, because meanwhile the round goes on.

var _path: String
var _task: int = -1 # of the WorkerThreadPool, -1 for none


func _init(path: String) -> void:
	_path = path


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _task >= 0: # own functions cannot be called any more
		WorkerThreadPool.wait_for_task_completion(_task)


## Rounds are those that were booked before this one: they tell later whether this one was booked too. `run` is everything that is
## needed to go on with it, empty if that is not possible any more.
func write(result: RoundResult, rounds: int, run: Dictionary = {}) -> void:
	_wait()
	var data: Dictionary = RoundMemory.of_result(result)
	data["rounds"] = rounds
	data["run"] = run
	_task = WorkerThreadPool.add_task(SaveFile.write.bind(_path, data))


## The content of the file, empty if there is none or if its round was booked in time. RoundMemory.result_from() reads it, and
## under "run" lies what Battlefield.resume() needs.
func read(rounds: int) -> Dictionary:
	_wait()
	var data: Dictionary = SaveFile.read(_path)
	return data if SaveFile.take_int(data, "rounds", -1) >= rounds else {}


## The whole file as it is, and back again.
func content() -> Dictionary:
	_wait()
	return SaveFile.read(_path)


func put(data: Dictionary) -> Error:
	_wait()
	return SaveFile.write(_path, data)


func clear() -> void:
	_wait()
	SaveFile.remove(_path)


func _wait() -> void:
	if _task >= 0:
		WorkerThreadPool.wait_for_task_completion(_task)
		_task = -1
