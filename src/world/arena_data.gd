class_name ArenaData
extends Resource
## One arena as a description. The generator makes an endless world of it, a different one for every seed.

enum Climate {
	OPEN, ## Night, rain and sun can come.
	DRY, ## Night can come, but no rain.
	NIGHT, ## It is always night, and rain can come.
	INSIDE, ## Neither of them.
}

@export var id: StringName
## German name for the menu.
@export var title: String = "":
	get:
		return Say.text(title)
@export var main_type: PokeType.Kind = PokeType.Kind.NORMAL
@export var music: StringName
## The pictures, see TileBook. Loaded only when the arena begins.
@export_file("*.tres") var tiles: String
@export var light: LightData
@export var weather: WeatherData
@export var climate: Climate = Climate.OPEN
## Whether snow lies there in winter and leaves fall in autumn, see Season.
@export var has_seasons: bool = true
## Weather that can come besides that of the climate.
@export var more_weather: Array[WeatherData.Kind] = []

@export_group("Ground")
## What the player can walk on or not. The first one lies everywhere, a later one lies on top of the earlier ones.
@export var grounds: Array[GroundData] = []
## Patches, paths, walls and rooms, painted one after the other.
@export var layers: Array[LayerData] = []
## The pieces the arena is put together from. With them it needs no layers, growths and landmarks.
@export var chunks: ChunkBook
## What the land can be like, one of them for each world. See LandStyle.
@export var styles: Array[LandStyle.Kind] = [LandStyle.Kind.PATCHWORK]
## Grounds that also cover large fields, by their tiles.
@export var fields: Array[StringName] = []
## The ground of large lakes or chasms, by its tiles. Empty: none.
@export var lake: StringName

@export_group("Things")
## Share of the squares of 8 x 8 cells that hold something.
@export_range(0.0, 1.0) var growth_share: float = 0.6
## Share of the squares of 16 x 16 cells that hold one large growth instead.
@export_range(0.0, 1.0) var large_share: float = 0.2
@export var growths: Array[GrowthData] = []
## Small things without a body, cell by cell.
@export var decorations: Array[DecorationData] = []

@export_group("Landmarks")
## Where many rounds begin. The others begin at one of the landmarks below or in the open.
@export var start: LandmarkData
## Cells per side of a square that holds one landmark at most.
@export var landmark_square: int = 52
@export_range(0.0, 1.0) var landmark_share: float = 0.85
@export var landmarks: Array[LandmarkData] = []
