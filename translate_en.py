"""Switch the live page and its metadata to English."""
import json
import re
from pathlib import Path

live = Path(__file__).parent / "live"
R = [
    ("<title>Живой мозг мухи</title>", "<title>Live Fly Brain</title>"),
    ('aria-label="Трёхмерная модель мозга дрозофилы"', 'aria-label="3D model of the Drosophila brain"'),
    ('<div class="eyebrow">Живой мозг мухи</div>', '<div class="eyebrow">Live Fly Brain</div>'),
    ("Загружаю коннектом: 139 тысяч нейронов и 2,7 млн связей…", "Loading the connectome: 139,000 neurons and 2.7 million connections…"),
    ('aria-label="Чувства"', 'aria-label="Senses"'),
    ("<h1>Живой мозг мухи</h1>", "<h1>Live Fly Brain</h1>"),
    ("Все 139 тыс. нейронов дрозофилы (коннектом FlyWire) считаются прямо в браузере. Выберите чувство и смотрите, как сигнал проходит по мозгу.",
     "All 139,000 neurons of the fruit fly brain (FlyWire connectome) are simulated right in your browser. Pick a sense and watch the signal travel through the brain."),
    ('aria-label="Режим стимула"', 'aria-label="Stimulus mode"'),
    (">Импульс 100 мс<", ">100 ms pulse<"), (">Держать<", ">Hold<"),
    (">Сила стимула<", ">Stimulus strength<"),
    ('aria-label="Что показывать"', 'aria-label="View"'),
    (">Активность<", ">Activity<"), (">Куда ведут связи<", ">Where wiring leads<"),
    ("Утомление обонятельных нейронов (без него обонятельный центр зацикливается)",
     "Olfactory neuron fatigue (without it the antennal lobe gets stuck in a loop)"),
    ("3D-формы ключевых нейронов", "3D shapes of key neurons"),
    ("Мышь: вращение — левая кнопка, сдвиг — правая, зум — колесо. Наведите на вспышку, чтобы узнать нейрон; щелчок открывает карточку.",
     "Mouse: left button rotates, right button pans, wheel zooms. Hover over a flash to identify the neuron; click it to open its card."),
    ('aria-label="Отделы мозга"', 'aria-label="Brain regions"'),
    ('<span class="eyebrow">Время мозга</span><span class="num" id="clock">0.0 мс</span>',
     '<span class="eyebrow">Brain time</span><span class="num" id="clock">0.0 ms</span>'),
    ("Нейрон бегства DNp01", "Escape neuron DNp01"), ("Нейроны глотания MN9", "Swallowing neurons MN9"),
    (">0 / 0 Гц<", ">0 / 0 Hz<"), (">Покой<", ">Resting<"),
    ("Активны за последние 20 мс", "Active in the last 20 ms"),
    ("Шагов по возбуждающим связям от выбранных чувств", "Steps along excitatory connections from selected senses"),
    ('aria-label="Управление временем"', 'aria-label="Time controls"'),
    ('aria-label="Пауза">', 'aria-label="Pause">'),
    ("<span>Замедление</span>", "<span>Slow motion</span>"), ('aria-label="Замедление"', 'aria-label="Slow motion"'),
    (">Сбросить<", ">Reset<"), (">Отделы мозга<", ">Brain regions<"),
    ('aria-label="Закрыть"', 'aria-label="Close"'),
    ("Открыть нейрон в FlyWire Codex ↗", "Open neuron in FlyWire Codex ↗"),
    ('"Не удалось загрузить данные коннектома: " + e.message + ". Обновите страницу."',
     '"Could not load the connectome data: " + e.message + ". Reload the page."'),
    ('"Запускаю симуляцию…"', '"Starting the simulation…"'),
    ('sensory: "сенсорный", sensory_ascending: "сенсорный восходящий", central: "центральный", motor: "моторный"',
     'sensory: "sensory", sensory_ascending: "sensory ascending", central: "central", motor: "motor"'),
    ('descending: "нисходящий", ascending: "восходящий", optic: "зрительная доля", visual_projection: "зрительный проекционный"',
     'descending: "descending", ascending: "ascending", optic: "optic lobe", visual_projection: "visual projection"'),
    ('visual_centrifugal: "зрительный центробежный", endocrine: "эндокринный"',
     'visual_centrifugal: "visual centrifugal", endocrine: "endocrine"'),
    ('acetylcholine: "ацетилхолин (возбуждает)", gaba: "ГАМК (тормозит)", glutamate: "глутамат (тормозит)"',
     'acetylcholine: "acetylcholine (excitatory)", gaba: "GABA (inhibitory)", glutamate: "glutamate (inhibitory)"'),
    ('dopamine: "дофамин", serotonin: "серотонин", octopamine: "октопамин"',
     'dopamine: "dopamine", serotonin: "serotonin", octopamine: "octopamine"'),
    ('["—", "левое полушарие", "правое полушарие", "по центру"]', '["—", "left hemisphere", "right hemisphere", "midline"]'),
    ('sugar: "вкусовые рецепторы хоботка", bitter: "вкусовые рецепторы хоботка", fruit: "обонятельные нейроны DM1, DM4"',
     'sugar: "taste receptors on the proboscis", bitter: "taste receptors on the proboscis", fruit: "olfactory neurons DM1, DM4"'),
    ('co2: "нейроны V-гломерулы антенны", looming: "детекторы надвигающегося объекта", touch: "щетинки на голове"',
     'co2: "antennal V glomerulus neurons", looming: "approaching-object detectors", touch: "bristles on the head"'),
    ('sound: "джонстонов орган антенны", heat: "термосенсоры антенны"',
     'sound: "Johnston\'s organ in the antenna", heat: "antennal thermosensors"'),
    ('|| "без типа";', '|| "untyped";'),
    ('s.label.replace(/^Опасность: /, "")', 's.label.replace(/^Danger: /, "")'),
    ('<span class="tag">опасность</span>', '<span class="tag">danger</span>'),
    ("${s.idx.length} нейр.</small>", "${s.idx.length} neurons</small>"),
    ('["источник (стимул)", "1 синапс", "2 синапса", "3 синапса", "4 синапса", "5 синапсов"]',
     '["source (stimulus)", "1 synapse", "2 synapses", "3 synapses", "4 synapses", "5 synapses"]'),
    ('"Показано, куда сигнал может дойти по связям, даже если в симуляции он туда не доходит."',
     '"Shows where the signal could reach through the wiring, even if it does not get there in the simulation."'),
    ("`1 секунда на экране = ${sp} мс работы мозга`", "`1 second on screen = ${sp} ms of brain time`"),
    ('running ? "Пауза" : "Продолжить"', 'running ? "Pause" : "Resume"'),
    ('`Всего нейронов в группе: ${groupSize[gi].toLocaleString("ru")}`', '`Neurons in this group: ${groupSize[gi].toLocaleString("en")}`'),
    ('c.toLocaleString("ru")', 'c.toLocaleString("en")'),
    ("${hz(gfR)} Гц`", "${hz(gfR)} Hz`"), ("${hz(mnR)} Гц`", "${hz(mnR)} Hz`"),
    ('gfOn ? "Команда на прыжок и взлёт" : "Покой"', 'gfOn ? "Command: jump and take off" : "Resting"'),
    ('mnOn ? "Хоботок глотает" : "Покой"', 'mnOn ? "Proboscis is swallowing" : "Resting"'),
    ('(simStep * 0.1).toFixed(1) + " мс"', '(simStep * 0.1).toFixed(1) + " ms"'),
    ("`Компьютер не успевает: реальное замедление в ${Math.round(1 / Math.max(ratio, 0.01))} раз больше`",
     "`Your computer can't keep up: the actual slow-down is ${Math.round(1 / Math.max(ratio, 0.01))}× greater`"),
    ('hz(countSpikes(selected)) + " Гц"', 'hz(countSpikes(selected)) + " Hz"'),
    ("<dt>Отдел</dt>", "<dt>Region</dt>"), ("<dt>Класс</dt>", "<dt>Class</dt>"), ("<dt>Медиатор</dt>", "<dt>Transmitter</dt>"),
    ("<dt>Сторона</dt>", "<dt>Side</dt>"), ("<dt>Частота</dt>", "<dt>Firing rate</dt>"),
    ('custom.has(key) ? "Остановить стимуляцию" : `Стимулировать тип (${same.length} нейр.)`',
     'custom.has(key) ? "Stop stimulating" : `Stimulate this type (${same.length} neurons)`'),
    ('silencedTypes.has(key) ? "Включить обратно" : `Отключить тип (${same.length})`',
     'silencedTypes.has(key) ? "Turn back on" : `Silence this type (${same.length})`'),
]
p = live / "page.html"
s = p.read_text(encoding="utf-8")
for a, b in R:
    assert a in s, "missing: " + a[:70]
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("cyrillic left:", re.findall(r".{0,30}[А-Яа-яЁё]+.{0,30}", s))

SENSE_EN = {"sugar": "Sugar", "bitter": "Bitter", "fruit": "Fruit odor", "co2": "Danger: CO₂",
            "looming": "Danger: looming shadow", "touch": "Head touch", "sound": "Sound (song)", "heat": "Danger: heat"}
GROUP_EN = {"sensory": "Sensory inputs", "al": "Antennal lobe (smell)", "mb": "Mushroom bodies (memory)",
            "lh": "Lateral horn (innate responses)", "cx": "Central complex (navigation)", "visual": "Visual system",
            "descending": "Descending: commands to body", "motor": "Motor neurons", "central": "Other central"}
m = json.loads((live / "meta.json").read_text(encoding="utf-8"))
for k, v in m["senses"].items():
    v["label"] = SENSE_EN[k]
for g in m["groups"]:
    g["label"] = GROUP_EN[g["key"]]
(live / "meta.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
print("meta ok")
