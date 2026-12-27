class_name UpdateCheck
extends HTTPRequest
## Asks GitHub once for the newest release. Nothing about the player is sent, nobody waits for the answer, and without one
## everything stays as it is.

signal found

## Always this page, whatever the answer says.
const PAGE: String = "https://github.com/lokianer/pokemon-swarm-source/releases/latest"
const _QUESTION: String = "https://api.github.com/repos/lokianer/pokemon-swarm-source/releases/latest" # knows no drafts and no pre-releases
const _PATIENCE: float = 10.0 # seconds
const _LONGEST: int = 1024 * 1024 # bytes of an answer

## "1.0.9" if it can be had and is newer than this game, otherwise empty.
static var newer: String = ""
## The same as the release calls it: "v1.0.9".
static var tag: String = ""


func _init() -> void:
	timeout = _PATIENCE
	body_size_limit = _LONGEST
	use_threads = true
	request_completed.connect(_on_request_completed)


func ask() -> void:
	request(_QUESTION, ["Accept: application/vnd.github+json"])


func _on_request_completed(how: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if how != RESULT_SUCCESS or code != HTTPClient.RESPONSE_OK:
		return
	var answer: String = body.get_string_from_utf8()
	newer = read(answer, ProjectSettings.get_setting("application/config/version", "") as String)
	if newer:
		tag = str((JSON.parse_string(answer) as Dictionary)["tag_name"])
		found.emit()


## The version in an answer, empty if it is not newer than the own one or makes no sense.
static func read(answer: String, own: String) -> String:
	var json: JSON = JSON.new() # unlike JSON.parse_string() it does not complain about a broken answer
	if json.parse(answer) != OK or not json.data is Dictionary:
		return ""
	var version: String = str((json.data as Dictionary).get("tag_name", "")).trim_prefix("v").trim_prefix(".")
	return version if is_newer(version, own) else ""


## Compares number by number: 1.0.10 is newer than 1.0.9.
static func is_newer(version: String, own: String) -> bool:
	var theirs: PackedInt32Array = _numbers(version)
	var ours: PackedInt32Array = _numbers(own)
	if theirs.is_empty() or ours.is_empty():
		return false
	for i: int in maxi(theirs.size(), ours.size()):
		var one: int = theirs[i] if i < theirs.size() else 0
		var other: int = ours[i] if i < ours.size() else 0
		if one != other:
			return one > other
	return false


## Empty if it is anything else than a few numbers with dots between them.
static func _numbers(version: String) -> PackedInt32Array:
	var found_numbers: PackedInt32Array = []
	for part: String in version.split("."):
		if part.length() > 4 or not part.is_valid_int() or part.to_int() < 0:
			return []
		found_numbers.append(part.to_int())
	return found_numbers if found_numbers.size() <= 4 else PackedInt32Array()
