class_name DiscordStatus
extends Node
## Shows in the Discord profile of the player what is being played: who leads, at which level, where and for how long. Nothing goes out
## unless it is turned on in the settings, and without Discord nothing happens. The talking is done in a thread of its own.

const _APP: String = "1587798516103643271" # not a secret, every copy of the game has it
const _PICTURE: String = "logo" # its name on the page of the app at Discord
const _EVERY: float = 5.0 # seconds: Discord takes no more than five changes in twenty
const _AGAIN: float = 30.0 # seconds until it is tried again if Discord was not there
const _DRIFT: int = 4 # seconds that the clock of a round may be off before the start is set anew

## Gives what is shown, as from activity(). Empty takes it away.
var source: Callable

var _shown: Dictionary = {}
var _wait: float = 0.0
var _thread: Thread
var _call: Semaphore = Semaphore.new()
var _lock: Mutex = Mutex.new()
var _next: Dictionary = {} # from here on both sides, only under the lock
var _is_over: bool = false
var _has_failed: bool = false


static func is_possible() -> bool:
	return OS.has_feature("pc")


## In the menus, or without a round.
static func at_home() -> Dictionary:
	return {"details": Say.text("Im Menü")}


static func activity(field: Battlefield, now: int) -> Dictionary:
	if field == null or field.setup == null or field.state == Battlefield.State.ENDED:
		return at_home()
	var arena: ArenaData = ArenaBook.find(field.stage.arena)
	var news: Dictionary = {
		"details": "%s, %s" % [field.sheet.species.title, Say.text("Level %d") % field.progress.level],
		"state": Say.text("Pause") if field.state == Battlefield.State.PAUSED else arena.title if arena else "",
	}
	if news["state"] == "": # Discord wants no empty text
		news.erase("state")
	if field.state == Battlefield.State.RUNNING:
		news["timestamps"] = {"start": now - floori(field.clock)}
	return news


## The same start as before if it is only off by a moment, otherwise every look would be a change.
static func steady(news: Dictionary, before: Dictionary) -> Dictionary:
	if news.has("timestamps") and before.has("timestamps") and absi(news["timestamps"]["start"] - before["timestamps"]["start"]) <= _DRIFT:
		news["timestamps"] = before["timestamps"]
	return news


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = _EVERY
	var news: Dictionary = steady(source.call() as Dictionary, _shown)
	_lock.lock()
	var has_failed: bool = _has_failed
	_has_failed = false
	_lock.unlock()
	if has_failed:
		_shown = {}
		_wait = _AGAIN
	elif news != _shown:
		_shown = news.duplicate(true)
		_tell(news)


func _tell(news: Dictionary) -> void:
	if _thread == null:
		_thread = Thread.new()
		_thread.start(_talk)
	_lock.lock()
	_next = news
	_lock.unlock()
	_call.post()


func _talk() -> void:
	var line: DiscordLine = DiscordLine.new()
	while true:
		_call.wait()
		_lock.lock()
		var news: Dictionary = _next
		var is_over: bool = _is_over
		_lock.unlock()
		if is_over:
			break
		if news.is_empty():
			line.close() # Discord takes the status away by itself
			continue
		if not line.is_open() and not line.open(_APP) or not line.say(DiscordLine.Kind.NEWS, _message(news)):
			line.close()
			_lock.lock()
			_has_failed = true
			_lock.unlock()
	line.close()


static func _message(news: Dictionary) -> Dictionary:
	var whole: Dictionary = news.duplicate(true)
	whole["assets"] = {"large_image": _PICTURE, "large_text": "Pokémon Swarm"}
	return {"cmd": "SET_ACTIVITY", "nonce": str(Time.get_ticks_usec()), "args": {"pid": OS.get_process_id(), "activity": whole}}


func _exit_tree() -> void:
	if _thread == null:
		return
	_lock.lock()
	_is_over = true
	_lock.unlock()
	_call.post()
	var end: int = Time.get_ticks_msec() + 500
	while _thread.is_alive() and Time.get_ticks_msec() < end: # a Discord that hangs must not keep the game open
		OS.delay_msec(5)
	if not _thread.is_alive():
		_thread.wait_to_finish()
	_thread = null
