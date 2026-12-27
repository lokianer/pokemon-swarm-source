class_name SaveTransfer
extends RefCounted
## A save in one file, to go on with it on another device: the profile and, if there is one, the round that was put aside.
## Profile.to_transfer() makes the table, Profile.take_over() reads it.

enum Problem {
	NONE,
	FOREIGN, ## Not a save of this game, or it cannot be read.
	NEWER, ## From a later version of the game.
}

const _GAME: String = "pokemon-swarm"
const _VERSION: int = 1
const _LARGEST: int = 16 * 1024 * 1024 # bytes. A save has less than one million

var problem: Problem = Problem.FOREIGN
var profile: Dictionary = {}
## The content of a Checkpoint file, empty without a round.
var round_data: Dictionary = {}


static func pack(own_profile: Dictionary, own_round: Dictionary) -> Dictionary:
	return {"game": _GAME, "version": _VERSION, "profile": own_profile, "round": own_round}


static func unpack(data: Dictionary) -> SaveTransfer:
	var found: SaveTransfer = SaveTransfer.new()
	if data.get("game") != _GAME or not data.get("profile") is Dictionary or not RoundMemory.is_number(data.get("version")):
		return found
	if int(data["version"] as float) > _VERSION:
		found.problem = Problem.NEWER
		return found
	found.profile = data["profile"]
	if RoundMemory.is_number(found.profile.get("version")) and int(found.profile["version"] as float) > Profile.VERSION:
		found.problem = Problem.NEWER
		return found
	if found.preview().needs_first_choice(): # nobody in it
		return found
	var kept: Variant = data.get("round")
	if kept is Dictionary and (kept as Dictionary).get("run") is Dictionary and RoundMemory.is_usable((kept as Dictionary)["run"] as Dictionary):
		found.round_data = kept
	found.problem = Problem.NONE
	return found


func has_run() -> bool:
	return not round_data.is_empty()


## The save as it would be, to look at. It is never written.
func preview() -> Profile:
	return Profile.new(profile.duplicate(true))


## The path may also be one of those that Android gives for a chosen file.
static func write_file(path: String, own: Profile) -> Error:
	var text: String = JSON.stringify(own.to_transfer(), "", false, true)
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(text)
	file.close()
	return OK if _read_text(path) == text else ERR_FILE_CANT_WRITE


static func read_file(path: String) -> SaveTransfer:
	var json: JSON = JSON.new()
	var text: String = _read_text(path)
	if not text.begins_with("{") or json.parse(text) != OK or not json.data is Dictionary:
		return SaveTransfer.new()
	return unpack(json.data as Dictionary)


static func _read_text(path: String) -> String:
	var file: FileAccess = FileAccess.open(path, FileAccess.READ)
	if file == null or file.get_length() > _LARGEST:
		return ""
	var bytes: PackedByteArray = file.get_buffer(file.get_length())
	return bytes.get_string_from_utf8() if not bytes.is_empty() and bytes[0] == 0x7b else ""
