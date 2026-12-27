class_name WalkingSheets
extends RefCounted
## Loads the walking pictures of whole generations in the background, so that nobody waits while the thumb pulls the collection
## from one generation into the next.

static var _ready: Dictionary[Vector2i, Texture2D] = {}


## Says whether the pictures are there. If they are not, they are on their way now.
static func has(generation: int, shiny: bool = false) -> bool:
	var key: Vector2i = Vector2i(generation, 1 if shiny else 0)
	if _ready.has(key):
		return true
	var file: String = SpeciesBook._SHEET % [generation, "_shiny" if shiny else ""]
	match ResourceLoader.load_threaded_get_status(file):
		ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			ResourceLoader.load_threaded_request(file)
		ResourceLoader.THREAD_LOAD_LOADED, ResourceLoader.THREAD_LOAD_FAILED:
			ResourceLoader.load_threaded_get(file)
			_ready[key] = SpeciesBook.sheet(generation, shiny)
			return true
	return false
