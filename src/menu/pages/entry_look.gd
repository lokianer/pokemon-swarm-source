class_name EntryLook
extends RefCounted
## What an entry on the lower screen says and shows.

var title: String = ""
var font: FontFile = Lettering.MEDIUM
## Short lines below the title, the most important one first. Where it is low they stand in one line or only the first one is left.
var facts: Array[String] = []
## A sentence in their place, which is broken into lines where it has to.
var text: String = ""
## A bar below them, if it is 0 or more.
var share: float = -1.0
## A big picture, two frames of 64 x 64: HeroBook.picture(25). Or a small one as a whole.
var picture: Texture2D
## 2: an icon exactly twice as large.
var times: float = 1.0
## The Pokémon on it is not known yet, so only its shape is to be seen.
var is_secret: bool = false
## Something good waits here: it glows gold, even when another one is marked.
var glows: bool = false
## Type whose light fills the screen when it is marked.
var kind: PokeType.Kind = PokeType.Kind.NORMAL
## Species that run through it then, by national number. Empty: some of its type.
var flock: PackedInt32Array = []

## Only for the rows of a list: who walks there and a word at the right end.
var number: int = 0
var shiny: bool = false
var value: String = ""
## Room at the left end, for a picture that the page draws there.
var indent: float = 0.0
## Out of reach, or there is nothing yet.
var is_pale: bool = false


static func make(new_title: String, new_font: FontFile, new_facts: Array[String] = [], new_kind: PokeType.Kind = PokeType.Kind.NORMAL, new_picture: Texture2D = null, new_share: float = -1.0) -> EntryLook:
	var look: EntryLook = EntryLook.new()
	look.title = new_title
	look.font = new_font
	look.facts = new_facts
	look.kind = new_kind
	look.picture = new_picture
	look.share = new_share
	return look
