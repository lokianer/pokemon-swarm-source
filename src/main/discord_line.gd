class_name DiscordLine
extends RefCounted
## The line to the Discord app on the same computer: a named pipe on Windows, a socket elsewhere. Reading from it waits, so all of
## this belongs into a thread. Every message is a kind, a length and a JSON text, and each of ours gets one answer.

enum Kind { HELLO, NEWS, CLOSED, PING, PONG }

const _LINES: int = 10 # Discord takes the first free one of them
const _LONGEST: int = 256 * 1024 # bytes of an answer
const _PATIENCE: int = 3000 # milliseconds, only for a socket

var _pipe: FileAccess
var _socket: StreamPeerUDS


## True if Discord is there and knows the game.
func open(app: String) -> bool:
	for number: int in _LINES:
		if _connect("discord-ipc-%d" % number):
			if say(Kind.HELLO, {"v": 1, "client_id": app}):
				return true
			close()
	return false


func is_open() -> bool:
	return _pipe != null or _socket != null


func close() -> void:
	_pipe = null
	if _socket:
		_socket.disconnect_from_host()
	_socket = null


## Sends a message and takes the answer. False if Discord is gone or does not want it.
func say(kind: Kind, data: Dictionary) -> bool:
	if not _send(pack(kind, JSON.stringify(data))):
		return false
	for i: int in 5: # it may ask in between whether we are still there
		var head: PackedByteArray = _take(8)
		if head.size() < 8:
			return false
		var long: int = head.decode_u32(4)
		if long > _LONGEST:
			return false
		var body: PackedByteArray = _take(long)
		if body.size() < long:
			return false
		match head.decode_u32(0):
			Kind.PING:
				if not _send(pack(Kind.PONG, body.get_string_from_utf8())):
					return false
			Kind.NEWS:
				return is_fine(body.get_string_from_utf8())
			_:
				return false
	return false


static func pack(kind: Kind, text: String) -> PackedByteArray:
	var body: PackedByteArray = text.to_utf8_buffer()
	var head: PackedByteArray = []
	head.resize(8)
	head.encode_u32(0, kind)
	head.encode_u32(4, body.size())
	return head + body


static func is_fine(answer: String) -> bool:
	var json: JSON = JSON.new()
	return json.parse(answer) == OK and json.data is Dictionary and (json.data as Dictionary).get("evt") != "ERROR"


func _connect(line: String) -> bool:
	if OS.has_feature("windows"):
		_pipe = FileAccess.open("\\\\?\\pipe\\" + line, FileAccess.READ_WRITE)
		return _pipe != null
	for variable: String in ["XDG_RUNTIME_DIR", "TMPDIR", "TMP", "TEMP"]:
		var folder: String = OS.get_environment(variable)
		if folder and _reach(folder.path_join(line)):
			return true
	return _reach("/tmp/" + line)


func _reach(path: String) -> bool:
	_socket = StreamPeerUDS.new()
	if _socket.connect_to_host(path) == OK:
		var end: int = Time.get_ticks_msec() + _PATIENCE
		while _socket.poll() == OK and _socket.get_status() == StreamPeerSocket.STATUS_CONNECTING and Time.get_ticks_msec() < end:
			OS.delay_msec(10)
		if _socket.get_status() == StreamPeerSocket.STATUS_CONNECTED:
			return true
	_socket = null
	return false


func _send(bytes: PackedByteArray) -> bool:
	if _pipe:
		var is_sent: bool = _pipe.store_buffer(bytes)
		_pipe.flush()
		return is_sent
	return _socket != null and _socket.put_data(bytes) == OK


func _take(count: int) -> PackedByteArray:
	if _pipe:
		return _pipe.get_buffer(count)
	var end: int = Time.get_ticks_msec() + _PATIENCE
	while _socket.poll() == OK and _socket.get_status() == StreamPeerSocket.STATUS_CONNECTED and _socket.get_available_bytes() < count:
		if Time.get_ticks_msec() > end:
			return PackedByteArray()
		OS.delay_msec(10)
	return _socket.get_data(count)[1] if _socket.get_available_bytes() >= count else PackedByteArray()
