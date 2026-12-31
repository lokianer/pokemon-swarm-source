class_name CodePage
extends MenuPage
## Takes the code of a challenge, sign by sign or from the clipboard. The last sign is enough, nothing has to be confirmed.

const _IN_A_ROW: int = 8
const _SIGN: String = "sign_"

var text: String = ""

var _is_wrong: bool = false


func title() -> String:
	return Say.text("CODE EINGEBEN")


func rows() -> Array[Array]:
	var keys: Array[StringName] = []
	for letter: String in Challenge.SIGNS:
		keys.append(StringName(_SIGN + letter))
	var all: Array[Array] = []
	for from: int in range(0, keys.size(), _IN_A_ROW):
		all.append(keys.slice(from, from + _IN_A_ROW))
	all.append([&"paste", &"delete", BACK])
	return all


func kind(_entry: StringName) -> PokeType.Kind:
	return PokeType.Kind.FIGHTING


func look(entry: StringName) -> EntryLook:
	match entry:
		&"delete": return EntryLook.make("<", Lettering.MEDIUM, [], kind(entry))
		&"paste": return EntryLook.make(Say.text("EINFÜGEN"), Lettering.SMALL, [], kind(entry))
		BACK: return EntryLook.make(Say.text("ZURÜCK"), Lettering.SMALL, [], kind(entry))
	return EntryLook.make(String(entry).trim_prefix(_SIGN), Lettering.MEDIUM, [], kind(entry))


func upper_key(_entry: StringName) -> String:
	return "code %s %s" % [text, _is_wrong]


func poster(_entry: StringName) -> Poster:
	var show: Poster = Poster.make(kind(marked), Say.text("CODE"), Challenge.split(text) if text else "----", [Say.text("%d von %d Zeichen") % [text.length(), Challenge.LENGTH]], HeroBook.picture(68))
	if _is_wrong:
		show.lines.append(Say.text("Dieser Code ist ungültig."))
	return show


func choose(entry: StringName) -> void:
	_is_wrong = false
	match entry:
		&"delete":
			text = text.left(-1)
		&"paste":
			text = Challenge.clean(DisplayServer.clipboard_get() if DisplayServer.has_feature(DisplayServer.FEATURE_CLIPBOARD) else "").left(Challenge.LENGTH)
			_take()
		_:
			if text.length() < Challenge.LENGTH:
				text += String(entry).trim_prefix(_SIGN)
				if text.length() == Challenge.LENGTH:
					_take()
	flow.change_picture()


func _take() -> void:
	var found: Challenge = Challenge.read(text)
	_is_wrong = found == null
	if found:
		flow.replace(ChallengeStartPage.new(found))
