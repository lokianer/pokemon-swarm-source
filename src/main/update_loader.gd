class_name UpdateLoader
extends HTTPRequest
## Loads a newer version for a PC, compares it with the checksum beside it and puts it in the place of this program. Only begins
## when the player asks for it. Everywhere else, and when something goes wrong, the download page has to do.

signal changed
## The new version has been started, this one can go.
signal replaced

enum State { WAITING, LOADING, READY, FAILED }

const _FILE: String = "https://github.com/lokianer/pokemon-swarm-source/releases/download/%s/pokemon-swarm-%s.exe"
const _PATIENCE: float = 15.0 # seconds for the checksum
const _LARGEST: int = 1024 * 1024 * 1024
const _CHUNK: int = 1024 * 1024
const _STEP: float = 0.05 # how often the menu hears about it
const _TIDY_AFTER: float = 5.0 # seconds until the version before has surely ended

## Null where a program cannot replace itself: on Android and in the editor.
static var current: UpdateLoader

var state: State = State.WAITING
var share: float = 0.0

var _program: String = OS.get_executable_path()
var _expected: String = ""


static func is_possible() -> bool:
	return OS.has_feature("windows") and OS.has_feature("template")


func _init() -> void:
	use_threads = true
	download_chunk_size = _CHUNK
	request_completed.connect(_on_request_completed)


func _ready() -> void:
	get_tree().create_timer(_TIDY_AFTER).timeout.connect(_tidy)


func _process(_delta: float) -> void:
	if state == State.LOADING and download_file and get_body_size() > 0:
		var now: float = float(get_downloaded_bytes()) / get_body_size()
		if now >= share + _STEP:
			share = now
			changed.emit()


## What a press on the entry in the main menu does.
func press() -> void:
	match state:
		State.WAITING:
			share = 0.0
			_expected = ""
			download_file = ""
			body_size_limit = _CHUNK
			timeout = _PATIENCE
			_enter(State.LOADING if request(_address() + ".sha256") == OK else State.FAILED)
		State.READY:
			_install()
		State.FAILED:
			OS.shell_open(UpdateCheck.PAGE)


func _address() -> String:
	return _FILE % [UpdateCheck.tag, UpdateCheck.newer]


func _on_request_completed(how: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if how != RESULT_SUCCESS or code != HTTPClient.RESPONSE_OK:
		_give_up()
	elif _expected == "":
		_expected = checksum_in(body.get_string_from_utf8())
		download_file = _program + ".new"
		body_size_limit = _LARGEST
		timeout = 0.0 # as long as it takes
		if _expected == "" or request(_address()) != OK:
			_give_up()
	elif FileAccess.get_sha256(download_file) != _expected:
		_give_up()
	else:
		_enter(State.READY)


func _install() -> void:
	if not swap(_program, _program + ".new"):
		_give_up()
		return
	var arguments: PackedStringArray = OS.get_cmdline_args()
	if not OS.get_cmdline_user_args().is_empty():
		arguments.append("--")
		arguments.append_array(OS.get_cmdline_user_args())
	if OS.create_process(_program, arguments) > 0:
		replaced.emit()
		return
	DirAccess.remove_absolute(_program)
	DirAccess.rename_absolute(_program + ".old", _program)
	_enter(State.FAILED)


func _give_up() -> void:
	if FileAccess.file_exists(_program + ".new"):
		DirAccess.remove_absolute(_program + ".new")
	_enter(State.FAILED)


func _enter(next: State) -> void:
	state = next
	changed.emit()


## What an update has left behind.
func _tidy() -> void:
	for ending: String in [".old", ".new"]:
		if state == State.WAITING and FileAccess.file_exists(_program + ending):
			DirAccess.remove_absolute(_program + ending)


## Windows lets a running program change its name, but not be overwritten. So the old one moves aside and is deleted by the new one.
static func swap(program: String, fresh: String) -> bool:
	var old: String = program + ".old"
	if FileAccess.file_exists(old):
		DirAccess.remove_absolute(old)
	if DirAccess.rename_absolute(program, old) != OK:
		return false
	if DirAccess.rename_absolute(fresh, program) != OK:
		DirAccess.rename_absolute(old, program)
		return false
	return true


## The first word of a .sha256 file, empty if that is none.
static func checksum_in(text: String) -> String:
	var word: String = text.strip_edges().get_slice(" ", 0).to_lower()
	return word if word.length() == 64 and word.is_valid_hex_number() else ""
