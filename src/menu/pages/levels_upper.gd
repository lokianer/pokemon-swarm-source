class_name LevelsUpper
extends PosterUpper
## The levels of a round run into the nest. Whenever a mark is full it lights up and everybody jumps for joy.

const _WAIT: float = 0.3

var reward: RoundReward

var _golden: Array[bool] = []
var _lit: Array[float] = []


## `golden` says for each mark that was filled whether it is a golden one.
func _init(new_poster: Poster, new_reward: RoundReward, golden: Array[bool]) -> void:
	super(new_poster)
	reward = new_reward
	_golden = golden
	is_running = true
	are_words_moving = true
	_count(0.0)


## Seconds until everything has run in.
static func time_for(levels: int) -> float:
	return _WAIT + clampf(0.7 + levels * 0.007, 0.8, 2.2)


func has_marks() -> bool:
	return not _golden.is_empty()


func lit_at(place: int) -> float:
	return _lit[place] if place < _lit.size() else INF


func step(_delta: float) -> void:
	_count(ease(clampf((age - _WAIT) / (time_for(reward.levels) - _WAIT), 0.0, 1.0), 0.45))


func _count(share: float) -> void:
	var each: float = GrowthRules.values().mark_levels
	var full: float = reward.levels_before + reward.levels * share
	poster.headline = "+%d" % roundi(reward.levels * share)
	poster.share = fmod(full, each) / each
	while _lit.size() < mini(_golden.size(), floori(full / each)):
		poster.marks.append(_golden[_lit.size()])
		_lit.append(age)
		sheet.herd.startle(_feet())
