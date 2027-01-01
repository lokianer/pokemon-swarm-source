class_name LocalText
extends RefCounted
## Numbers, times and lists as they are written in the language of the player.


const _MILLION: int = 1000000
const _MONTHS: Array[String] = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


## 1324 → "1.324", from a million on short: 1234567 → "1,23 Mio."
static func count(value: int) -> String:
	if absi(value) >= _MILLION:
		return ("-" if value < 0 else "") + _short(absi(value))
	var text: String = str(absi(value))
	for at: int in range(text.length() - 3, 0, -3):
		text = text.insert(at, "," if Say.is_english else ".")
	return "-" + text if value < 0 else text


## Three digits and the word for the rest, cut off instead of rounded: nobody has a million before it is really there.
static func _short(value: int) -> String:
	var unit: int = _MILLION * 1000 if value >= _MILLION * 1000 else _MILLION
	var word: String = ("B" if Say.is_english else " Mrd.") if unit > _MILLION else ("M" if Say.is_english else " Mio.")
	var whole: int = floori(float(value) / unit)
	var places: int = maxi(0, 3 - str(whole).length())
	if places == 0:
		return count(whole) + word
	var behind: String = str(floori(float(value % unit) * 100.0 / unit)).pad_zeros(2).left(places).rstrip("0")
	return str(whole) + (("." if Say.is_english else ",") + behind if behind else "") + word


## Only the word that belongs to the number.
static func noun(number: int, one: String, more: String) -> String:
	return one if number == 1 else more


## One or many: many(1, "Kampf", "Kämpfe") → "1 Kampf"
static func many(value: int, one: String, more: String) -> String:
	return "%s %s" % [count(value), one if value == 1 else more]


## 1.25 → "1,3"
static func decimal(value: float) -> String:
	var text: String = "%.1f" % value
	return text if Say.is_english else text.replace(".", ",")


## 0.149 → "15 %"
static func percent(share: float) -> String:
	return ("%d%%" if Say.is_english else "%d %%") % roundi(share * 100.0)


## Seconds → "13 Std. 24 Min."
static func duration(seconds: int) -> String:
	var minutes: int = floori(seconds / 60.0)
	if minutes < 60:
		return Say.text("%d Min.") % minutes
	return Say.text("%s Std. %d Min.") % [count(floori(minutes / 60.0)), minutes % 60]


## Unix time → "26.12.2026" in the time zone of the device.
static func day(unix_time: int) -> String:
	var shift: int = Time.get_time_zone_from_system()["bias"]
	var date: Dictionary = Time.get_date_dict_from_unix_time(unix_time + shift * 60)
	if Say.is_english:
		return "%d %s %d" % [date["day"], _MONTHS[(date["month"] as int) - 1], date["year"]]
	return "%02d.%02d.%d" % [date["day"], date["month"], date["year"]]


## 20261226 → "26.12.2026"
static func day_of(number: int) -> String:
	var year: int = floori(number / 10000.0)
	var month: int = clampi(floori(number / 100.0) % 100, 1, 12)
	return "%d %s %d" % [number % 100, _MONTHS[month - 1], year] if Say.is_english else "%02d.%02d.%d" % [number % 100, month, year]


## Unix time → 20261226, the day on this device as a number that grows.
static func day_number(unix_time: int) -> int:
	var shift: int = Time.get_time_zone_from_system()["bias"]
	var date: Dictionary = Time.get_date_dict_from_unix_time(unix_time + shift * 60)
	return (date["year"] as int) * 10000 + (date["month"] as int) * 100 + (date["day"] as int)


## "Eis oder Flug"
static func types(kinds: Array[PokeType.Kind], word: String = Say.text("oder")) -> String:
	var titles: PackedStringArray = []
	for kind: PokeType.Kind in kinds:
		titles.append(PokeType.title(kind))
	return (" %s " % word).join(titles)
