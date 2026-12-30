class_name Jukebox
extends Node
## Everything the game lets be heard: one piece of music, now and then a fanfare, effects and cries.
##
## All titles are in data/sounds.json, tools/render_sound.py makes the files out of it and adds new ones. Attacks sound
## like their type: &"attack_fire", &"attack_water" and so on.
##
## A swarm asks for far more effects than anybody wants to hear. So each has a shortest gap, a highest number at once and a
## little change of pitch, and gets quieter the more often it comes. Some places stay free for what is important.
## A title that does not exist is one error in the log, and the game goes on without it.

## An effect or a cry really starts. Not every wish comes true.
signal started(title: StringName, pitch: float, volume_db: float)

const LIST: String = "res://data/sounds.json"
const CRIES: int = 1025
const _CRIES: String = "res://assets/sound/cries.pack"
const _FOLDER: String = "res://assets/sound"
const _KEPT_CRIES: int = 12 # stay in memory
const _HUSHED: float = 0.4 # share of the music that is left behind a pause
const _HUSH_TIME: float = 0.5 # seconds
const _LONGEST_STEP: float = 0.1 # seconds; when the app wakes up again, the sound goes on where it stopped

static var _list: Dictionary = {}


## How often an effect may be heard, and how often it was lately.
class Rule:
	extends RefCounted
	var title: StringName
	var stream: AudioStream
	var gap: float # seconds between two starts, at least
	var voices: int # at once, at most
	var spread: float # random change of pitch: 0.04 is up to 4 % higher or lower
	var important: bool # may use the places that are kept free
	var last: float = -INF # start
	var heat: float = 0.0 # one more with every start, cools down by itself

	func _init(own_title: StringName, entry: Dictionary) -> void:
		title = own_title
		gap = entry.get("gap", 0.08)
		voices = roundi(entry.get("voices", 2.0) as float)
		spread = entry.get("spread", 0.04)
		important = entry.get("important", false)


class Voice:
	extends RefCounted
	var rule: Rule
	var ends: float


## There are two record players: one fades out while the other one starts.
class Deck:
	extends RefCounted
	var player: AudioStreamPlayer
	var title: StringName = &""
	var gain: float = 0.0
	var rise: float = 0.0 # seconds until it is as loud as it should be


@export_group("Music")
## Seconds in which the old piece disappears behind the new one.
@export var fade_over: float = 0.8
## Seconds until a new piece is there. Short, its beginning belongs to it.
@export var fade_in: float = 0.2
## Seconds in which the music makes room for a fanfare, and in which it comes back.
@export var fade_away: float = 0.12
@export var fade_back: float = 0.8
@export_group("Effects")
## Effects and cries at once, and how many of these places only important ones get.
@export var most_voices: int = 12
@export var kept_free: int = 4
## Seconds after which an effect that came often is nearly as loud as before.
@export var cooling: float = 0.5
## Decibels for every start that has not cooled down, and the most that is ever taken away.
@export var quieter: float = 1.5
@export var quietest: float = 6.0

## From 0.0 to 1.0, made for a slider: in the middle it sounds about half as loud.
var music_volume: float = 1.0:
	set(value):
		music_volume = clampf(value, 0.0, 1.0)
		_set_volume(&"Music", music_volume)
var effect_volume: float = 1.0:
	set(value):
		effect_volume = clampf(value, 0.0, 1.0)
		_set_volume(&"Effects", effect_volume)
var cry_volume: float = 1.0:
	set(value):
		cry_volume = clampf(value, 0.0, 1.0)
		_set_volume(&"Cries", cry_volume)
## The music steps back, for example while the round stands still.
var is_hushed: bool = false
## The piece that is heard or about to be, empty for none. Only for reading.
var piece: StringName = &""
## Gets every problem once. It is an error in the log, unless a test puts something else in here.
var complain: Callable = func(problem: String) -> void: push_error(problem)

var _clock: float = 0.0
var _rules: Dictionary[StringName, Rule] = {} # of the effects that were heard so far
var _cry_rule: Rule = Rule.new(&"cry", {"spread": 0.0, "important": true})
var _cries: Dictionary[int, AudioStream] = {}
var _voices: Array[Voice] = []
var _polyphony: AudioStreamPlaybackPolyphonic
var _throats: AudioStreamPlaybackPolyphonic # for the cries, they have a volume of their own
var _places: Dictionary[StringName, float] = {} # seconds at which a piece was left
var _from_start: bool = false
var _hush: float = 1.0
var _front: Deck = Deck.new()
var _back: Deck = Deck.new()
var _loading: String = "" # path of the piece that is on its way
var _fade_out: float = 0.0 # seconds, as stop_music() was told
var _fanfare_left: float = 0.0 # seconds
var _problems: Dictionary[String, bool] = {}
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()

@onready var _fanfare: AudioStreamPlayer = $Fanfare
@onready var _effects: AudioStreamPlayer = $Effects


## All titles of one part of the list: "music", "fanfares" or "effects".
static func titles(part: String) -> PackedStringArray:
	return PackedStringArray(_part(part).keys())


static func path_of(part: String, title: String) -> String:
	return "%s/%s/%s.%s" % [_FOLDER, part, title, "wav" if part == "effects" else "ogg"]


## The cry of this number in the National Dex. They lie in one file, because all of them begin with the same 3 KB: how long that
## beginning is, where each cry ends behind it, the beginning, the cries. tools/render_sound.py writes it.
static func cry_of(dex_number: int) -> AudioStreamOggVorbis:
	var file: FileAccess = FileAccess.open(_CRIES, FileAccess.READ)
	if file == null or dex_number < 1 or dex_number > CRIES:
		return null
	var beginning: int = file.get_32()
	file.seek(4 * (dex_number - 1))
	var from: int = file.get_32() if dex_number > 1 else 0
	file.seek(4 * dex_number)
	var to: int = file.get_32()
	var start: int = 4 * (CRIES + 1)
	file.seek(start)
	var bytes: PackedByteArray = file.get_buffer(beginning)
	file.seek(start + beginning + from)
	bytes.append_array(file.get_buffer(to - from))
	return AudioStreamOggVorbis.load_from_buffer(bytes) if to > from else null


static func _part(part: String) -> Dictionary:
	if _list.is_empty():
		_list = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	return _list[part]


func _ready() -> void:
	_front.player = $Music1
	_back.player = $Music2
	_effects.play()
	_polyphony = _effects.get_stream_playback()
	($Cries as AudioStreamPlayer).play()
	_throats = ($Cries as AudioStreamPlayer).get_stream_playback()
	_set_volume(&"Music", music_volume)
	_set_volume(&"Effects", effect_volume)
	_set_volume(&"Cries", cry_volume)


func _process(delta: float) -> void:
	var step: float = minf(delta, _LONGEST_STEP)
	_clock += step
	_fanfare_left = maxf(0.0, _fanfare_left - step)
	_hush = move_toward(_hush, _HUSHED if is_hushed else 1.0, step / _HUSH_TIME)
	var make_room: bool = _fanfare_left > 0.0
	if not make_room and piece != _front.title and not piece.is_empty():
		_change_piece()
	if make_room:
		_front.rise = fade_back
		_fade(_front, 0.0, fade_away, step)
	elif piece == _front.title:
		_fade(_front, 1.0, _front.rise, step)
	elif piece.is_empty():
		_fade(_front, 0.0, _fade_out, step)
	_fade(_back, 0.0, fade_over, step)


## Fades over to another piece. It goes on where it was left the last time, or begins `from_start`. The one that already
## plays just goes on.
func play_music(title: StringName, from_start: bool = false) -> void:
	if title != piece and _exists("music", title):
		piece = title
		_from_start = from_start


func stop_music(fade: float = 0.6) -> void:
	piece = &""
	_fade_out = fade


## The piece that can really be heard, and how many seconds of it have passed.
func on_air() -> StringName:
	return _front.title


func place() -> float:
	return _front.player.get_playback_position()


## Plays once. The music stops for it and goes on afterwards. Another piece that is asked for meanwhile waits for the end.
func play_fanfare(title: StringName) -> void:
	if not _exists("fanfares", title):
		return
	_fanfare.stream = load(path_of("fanfares", title))
	_fanfare.play()
	_fanfare_left = _fanfare.stream.get_length()


func play_effect(title: StringName, pitch: float = 1.0) -> void:
	if not _rules.has(title):
		if not _exists("effects", title):
			return
		_rules[title] = Rule.new(title, _part("effects")[title] as Dictionary)
		_rules[title].stream = load(path_of("effects", title))
	_start(_rules[title], _rules[title].stream, pitch)


## The cry of a Pokémon by its number in the National Dex.
func play_cry(species: int, pitch: float = 1.0) -> void:
	var dex_number: int = SpeciesBook.record(species).national if species >= 1 and species <= SpeciesBook.count() else species # regional forms sound like the usual ones
	if not _cries.has(dex_number):
		var cry: AudioStreamOggVorbis = cry_of(dex_number)
		if cry == null:
			_miss("cry %d" % dex_number, "Jukebox: no cry of number %d in %s" % [dex_number, _CRIES])
			return
		if _cries.size() >= _KEPT_CRIES:
			_cries.erase(_cries.keys()[0]) # the oldest one
		_cries[dex_number] = cry
	_start(_cry_rule, _cries[dex_number], pitch)


## What can be heard right now besides the music. Every cry is called &"cry".
func sounding() -> Array[StringName]:
	var found: Array[StringName] = []
	for voice: Voice in _voices:
		if voice.ends > _clock:
			found.append(voice.rule.title)
	return found


func _start(rule: Rule, stream: AudioStream, pitch: float) -> void:
	var is_cry: bool = rule == _cry_rule
	if (cry_volume if is_cry else effect_volume) <= 0.0 or _clock - rule.last < rule.gap:
		return
	var same: int = 0
	for i: int in range(_voices.size() - 1, -1, -1):
		if _voices[i].ends <= _clock:
			_voices.remove_at(i)
		elif _voices[i].rule == rule:
			same += 1
	if same >= rule.voices or _voices.size() >= (most_voices if rule.important else most_voices - kept_free):
		return
	rule.heat = rule.heat * exp((rule.last - _clock) / cooling) + 1.0
	rule.last = _clock
	var volume_db: float = -minf((rule.heat - 1.0) * quieter, quietest)
	var real_pitch: float = maxf(0.1, pitch * _rng.randf_range(1.0 - rule.spread, 1.0 + rule.spread))
	var voice: Voice = Voice.new()
	voice.rule = rule
	voice.ends = _clock + stream.get_length() / real_pitch
	_voices.append(voice)
	(_throats if is_cry else _polyphony).play_stream(stream, 0.0, volume_db, real_pitch)
	started.emit(rule.title, real_pitch, volume_db)


## Brings the wanted piece to the front, as soon as it is loaded. Until then the old one stays as it is.
func _change_piece() -> void:
	if _back.title != piece: # otherwise it is still fading out and only has to come back
		if not _back.title.is_empty(): # nobody is cut off, the third piece waits for the first one
			return
		var stream: AudioStream = _loaded_piece()
		if stream == null:
			return
		_back.player.stream = stream
		_back.player.play(0.0 if _from_start else _places.get(piece, 0.0) as float)
		_back.title = piece
		_back.gain = 0.0
	elif _from_start:
		_back.player.seek(0.0)
	_back.rise = fade_in
	var old: Deck = _front
	_front = _back
	_back = old


## Loads in the background, because a piece may come in the middle of a round. One after the other.
func _loaded_piece() -> AudioStream:
	if _loading.is_empty():
		_loading = path_of("music", piece)
		ResourceLoader.load_threaded_request(_loading)
	if ResourceLoader.load_threaded_get_status(_loading) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return null
	var path: String = _loading
	var stream: AudioStream = ResourceLoader.load_threaded_get(path)
	_loading = ""
	if path != path_of("music", piece): # another one was asked for meanwhile
		return null
	if stream == null: # a broken file, the engine has already said so
		piece = &""
	return stream


func _fade(deck: Deck, goal: float, seconds: float, step: float) -> void:
	if deck.title.is_empty():
		return
	deck.gain = move_toward(deck.gain, goal, step / maxf(seconds, 0.001))
	if deck.gain <= 0.0 and deck.title != piece:
		_places[deck.title] = deck.player.get_playback_position()
		deck.player.stop()
		deck.player.stream = null
		deck.title = &""
		return
	deck.player.volume_linear = sin(deck.gain * PI / 2.0) * _hush # two pieces together stay as loud as one
	deck.player.stream_paused = deck.gain <= 0.0 or music_volume <= 0.0


func _set_volume(bus: StringName, volume: float) -> void:
	AudioServer.set_bus_volume_linear(AudioServer.get_bus_index(bus), volume * volume)


func _exists(part: String, title: String) -> bool:
	var path: String = path_of(part, title)
	var found: bool = ResourceLoader.exists(path) and _part(part).has(title)
	if not found:
		_miss(path, "Jukebox: no \"%s\" among the %s. It has to be in %s and in %s" % [title, part, LIST, path])
	return found


func _miss(what: String, problem: String) -> void:
	if not _problems.has(what):
		_problems[what] = true
		complain.call(problem)
