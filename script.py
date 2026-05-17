"""
Satisfactory Production Optimizer v7 (Final)
=============================================
Полная версия с русскими названиями рецептов,
возвратом в главное меню после расчёта и
автоматическим исключением циклических рецептов.
"""

from dataclasses import dataclass, field
from itertools import product
from typing import Dict, List, Set, Optional, Tuple
import sys
import time

# ---------- Глобальные константы ----------
PRINT_DEPTH = 300  # Максимальная глубина отображения производственной цепочки
MAX_PLANS_PER_RECIPE = 50  # Максимум Парето-оптимальных планов для одного рецепта
PROGRESS_INTERVAL = 100  # Через сколько планов показывать точку прогресса

# ---------- Словари перевода (русский язык) ----------
RU_PRODUCT: Dict[str, str] = {
    "Automated_Wiring": "Автопроводка",
    "Smart_Plating": "Умная обшивка",
    "Versatile_Framework": "Универсальный каркас",
    "Modular_Engine": "Модульный двигатель",
    "Adaptive_Control_Unit": "Адаптивный блок управления",
    "Ballistic_Warp_Drive": "Баллистический варп-двигатель",
    "Biochemical_Sculptor": "Биохимический скульптор",
    "AI_Expansion_Server": "Сервер расширения ИИ",
    "Iron_Plate": "Железная пластина",
    "Iron_Rod": "Железный прут",
    "Screw": "Винт",
    "Reinforced_Iron_Plate": "Усиленная железная пластина",
    "Rotor": "Ротор",
    "Modular_Frame": "Модульный каркас",
    "Motor": "Мотор",
    "Stator": "Статор",
    "Steel_Beam": "Стальная балка",
    "Steel_Pipe": "Стальная труба",
    "Steel_Ingot": "Стальной слиток",
    "Wire": "Проволока",
    "Cable": "Кабель",
    "Copper_Ingot": "Медный слиток",
    "Iron_Ingot": "Железный слиток",
    "Concrete": "Бетон",
    "Encased_Industrial_Beam": "Железобетонная балка",
    "Heavy_Modular_Frame": "Тяжёлый модульный каркас",
    "Circuit_Board": "Печатная плата",
    "Copper_Sheet": "Медный лист",
    "Plastic": "Пластик",
    "Rubber": "Резина",
    "Fuel": "Топливо",
    "Heavy_Oil_Residue": "Мазут",
    "Polymer_Resin": "Полимерная смола",
    "Quickwire": "Сверхпроволока",
    "Caterium_Ingot": "Катерийный слиток",
    "Quartz_Crystal": "Кварцевый кристалл",
    "Silica": "Кремнезём",
    "Crystal_Oscillator": "Кварцевый резонатор",
    "Computer": "Компьютер",
    "High_Speed_Connector": "Скоростной разъём",
    "Electromagnetic_Control_Rod": "Электромагнитный регулирующий стержень",
    "Battery": "Аккумулятор",
    "Alclad_Aluminum_Sheet": "Дюралюминиевый лист",
    "Aluminum_Ingot": "Алюминиевый слиток",
    "Aluminum_Scrap": "Алюминиевый лом",
    "Alumina_Solution": "Раствор глинозёма",
    "Bauxite": "Боксит",
    "Water": "Вода",
    "Crude_Oil": "Сырая нефть",
    "Coal": "Уголь",
    "Iron_Ore": "Железная руда",
    "Copper_Ore": "Медная руда",
    "Limestone": "Известняк",
    "Raw_Quartz": "Сырой кварц",
    "Caterium_Ore": "Катериевая руда",
    "Sulfur": "Сера",
    "Uranium": "Уран",
    "Nitrogen_Gas": "Азот",
    "Biomass": "Биомасса",
    "Wood": "Древесина",
    "Empty_Canister": "Пустая канистра",
    "Packaged_Fuel": "Канистра топлива",
    "Non_fissile_Uranium": "Нерасщепляемый уран",
    "Encased_Plutonium_Cell": "Обетонированная плутониевая ячейка",
    "Encased_Uranium_Cell": "Обетонированная урановая ячейка",
    "Portable_Miner": "Переносной бур",
    "Plutonium_Pellet": "Плутониевый стержень",
    "Plutonium_Fuel_Rod": "Плутониевый топливный элемент",
    "Uranium_Fuel_Rod": "Урановый топливный элемент",
    "Beacon": "Радиомаяк",
    "Heat_Sink": "Радиатор",
    "Cooling_System": "Система охлаждения",
    "Fused_Modular_Frame": "Сплавленный модульный каркас",
    "Supercomputer": "Суперкомпьютер",
    "Turbo_Motor": "Турбомотор",
    "Turbo_Fuel": "Турботопливо",
    "Fabric": "Ткань",
    "Coal_Briquette": "Угольный брикет",
    "Black_Powder": "Чёрный порох",
    "Aluminum_Casing": "Алюминиевый корпус",
    "Radio_Control_Unit": "Блок радиоуправления",
    "Caterium_Circuit_Board": "Катерийная плата",
    "Petroleum_Coke": "Нефтяной кокс",
    "Sulfuric_Acid": "Серная кислота",
    "Thermal_Propulsion_Rocket": "Ракета на тепловой тяге",
    "Singularity_Cell": "Ячейка сингулярности",
    "Superposition_Oscillator": "Суперпозиционный резонатор",
    "Dark_Matter_Crystal": "Кристалл тёмной материи",
    "Dark_Matter_Residue": "Остаток тёмной материи",
    "Nuclear_Pasta": "Ядерная паста",
    "Copper_Powder": "Медный порошок",
    "Pressure_Conversion_Cube": "Куб преобразования давления",
    "SAM": "SAM",
    "Uranium_Cell": "Урановая ячейка",
    "Assembly_Director_System": "Система управления сборкой",
    "Magnetic_Field_Generator": "Генератор магнитного поля",
    "Neural-Quantum_Processor": "Нейро-квантовый процессор",
    "Excited_Photonic_Matter": "Возбуждённая фотонная материя",
    "Ficsite_Trigon": "Фицитовый тригон",
    "Ficsite_Ingot": "Фицитовый слиток"
}

RU_BUILDING: Dict[str, str] = {
    "Smelter": "Плавильня",
    "Constructor": "Конструктор",
    "Assembler": "Сборщик",
    "Manufacturer": "Производитель",
    "Refinery": "Нефтепереработчик",
    "Foundry": "Печь",
    "Blender": "Смеситель",
    "Particle_Accelerator": "Ускоритель частиц",
    "Quantum_Encoder": "Квантовый шифратор",
    "Miner": "Бур",
    "Water_Extractor": "Водоэкстрактор",
    "Oil_Extractor": "Нефтеэкстрактор"
}

RU_RECIPE: Dict[str, str] = {
    "Standard_Iron_Ore": "Железная руда",
    "Standard_Copper_Ore": "Медная руда",
    "Standard_Limestone": "Известняк",
    "Standard_Coal": "Уголь",
    "Standard_Crude_Oil": "Сырая нефть",
    "Standard_Water": "Вода",
    "Standard_SAM": "SAM",
    "Standard_Iron_Ingot": "Железный слиток",
    "Standard_Copper_Ingot": "Медный слиток",
    "Standard_Caterium_Ingot": "Катерийный слиток",
    "Standard_Concrete": "Бетон",
    "Standard_Iron_Plate": "Железная пластина",
    "Standard_Iron_Rod": "Железный прут",
    "Standard_Screw": "Винт",
    "Standard_Wire": "Проволока",
    "Standard_Cable": "Кабель",
    "Standard_Quickwire": "Сверхпроволока",
    "Standard_Steel_Beam": "Стальная балка",
    "Standard_Steel_Pipe": "Стальная труба",
    "Standard_Copper_Sheet": "Медный лист",
    "Standard_Quartz_Crystal": "Кварцевый кристалл",
    "Standard_Silica": "Кремнезём",
    "Standard_Aluminum_Casing": "Алюминиевый корпус",
    "Standard_Copper_Powder": "Медный порошок",
    "Standard_Ficsite_Ingot": "Фицитовый слиток",
    "Standard_Ficsite_Trigon": "Фицитовый тригон",
    "Standard_Reinforced_Iron_Plate": "Усиленная железная пластина",
    "Standard_Rotor": "Ротор",
    "Standard_Modular_Frame": "Модульный каркас",
    "Standard_Motor": "Мотор",
    "Standard_Stator": "Статор",
    "Standard_Encased_Industrial_Beam": "Железобетонная балка",
    "Standard_Circuit_Board": "Печатная плата",
    "Standard_Automated_Wiring": "Автопроводка",
    "Standard_Smart_Plating": "Умная обшивка",
    "Standard_Versatile_Framework": "Универсальный каркас",
    "Standard_Alclad_Aluminum_Sheet": "Дюралюминиевый лист",
    "Standard_Crystal_Oscillator": "Кварцевый резонатор",
    "Standard_Computer": "Компьютер",
    "Standard_High_Speed_Connector": "Скоростной разъём",
    "Standard_Electromagnetic_Control_Rod": "Электромагнитный регулирующий стержень",
    "Standard_Heavy_Modular_Frame": "Тяжёлый модульный каркас",
    "Standard_Battery": "Аккумулятор",
    "Standard_Modular_Engine": "Модульный двигатель",
    "Standard_Adaptive_Control_Unit": "Адаптивный блок управления",
    "Standard_Radio_Control_Unit": "Блок радиоуправления",
    "Standard_Fused_Modular_Frame": "Сплавленный модульный каркас",
    "Standard_Pressure_Conversion_Cube": "Куб преобразования давления",
    "Standard_Thermal_Propulsion_Rocket": "Ракета на тепловой тяге",
    "Standard_Singularity_Cell": "Ячейка сингулярности",
    "Standard_Superposition_Oscillator": "Суперпозиционный резонатор",
    "Standard_Ballistic_Warp_Drive": "Баллистический варп-двигатель",
    "Standard_Neural-Quantum_Processor": "Нейро-квантовый процессор",
    "Standard_Plastic": "Пластик",
    "Standard_Rubber": "Резина",
    "Standard_Fuel": "Топливо",
    "Standard_Heavy_Oil_Residue": "Мазут",
    "Standard_Polymer_Resin": "Полимерная смола",
    "Standard_Alumina_Solution": "Раствор глинозёма",
    "Standard_Aluminum_Scrap": "Алюминиевый лом",
    "Standard_Steel_Ingot": "Стальной слиток",
    "Standard_Aluminum_Ingot": "Алюминиевый слиток",
    "Standard_Dark_Matter_Residue": "Остаток тёмной материи",
    "Standard_Dark_Matter_Crystal": "Кристалл тёмной материи",
    "Standard_Nuclear_Pasta": "Ядерная паста",
    "Standard_Excited_Photonic_Matter": "Возбуждённая фотонная материя",
    "Standard_Biochemical_Sculptor": "Биохимический скульптор",
    "Standard_AI_Expansion_Server": "Сервер расширения ИИ",
    "Standard_Assembly_Director_System": "Система управления сборкой",
    "Standard_Magnetic_Field_Generator": "Генератор магнитного поля",
    "Automated_Speed_Wiring": "Скоростная автопроводка",
    "Classic_Battery": "Классический аккумулятор",
    "Alclad_Casing": "Дюралюминиевый корпус",
    "Electrode_Aluminum_Scrap": "Электрод-алюминиевый лом",
    "Instant_Scrap": "Быстрый лом",
    "Pure_Aluminum_Ingot": "Чистый алюминиевый слиток",
    "Fine_Concrete": "Отличный бетон",
    "Rubber_Concrete": "Резиновый бетон",
    "Wet_Concrete": "Сырой бетон",
    "Radio_Control_System": "Система радиоуправления",
    "Radio_Connection_Unit": "Блок радиосвязи",
    "Cast_Screw": "Литой винт",
    "Steel_Screw": "Стальной винт",
    "Steel_Coated_Plate": "Облицованная стальная пластина",
    "Coated_Iron_Plate": "Покрытая железная пластина",
    "Steel_Rod": "Стальной прут",
    "Iron_Alloy_Ingot": "Слиток железного сплава",
    "Pure_Iron_Ingot": "Слиток чистого железа",
    "Encased_Industrial_Pipe": "Железобетонная труба",
    "Rubber_Cable": "Защищённый кабель",
    "Insulated_Cable": "Изолированный кабель",
    "Superconducting_Cable": "Сверхпроводящий кабель",
    "Diluted_Packaged_Fuel": "Канистра разведённого топлива",
    "Pure_Caterium_Ingot": "Чистый катерийный слиток",
    "Pure_Quartz_Crystal": "Чистый кварцевый кристалл",
    "Insulated_Crystal_Oscillator": "Изолированный кварцевый резонатор",
    "Caterium_Computer": "Катерийный компьютер",
    "Crystal_Computer": "Кварцевый компьютер",
    "Cheap_Silica": "Дешёвый кремнезём",
    "Steamed_Copper_Sheet": "Пропаренный медный лист",
    "Pure_Copper_Ingot": "Чистый медный слиток",
    "Copper_Alloy_Ingot": "Слиток медного сплава",
    "Hardened_Frame": "Закалённый каркас",
    "Assembled_Modular_Frame": "Сборный каркас",
    "Precision_Motor": "Высокоточный мотор",
    "Electric_Motor": "Электромотор",
    "Fertile_Uranium": "Плодородный уран",
    "Instant_Plutonium_Cell": "Быстрая плутониевая ячейка",
    "Infused_Uranium_Cell": "Заряженная урановая ячейка",
    "Automated_Miner": "Автоматический бур",
    "Caterium_Circuit_Board": "Катерийная плата",
    "Silicon_Circuit_Board": "Кремниевая плата",
    "Electrode_Circuit_Board": "Электродная плата",
    "Recycled_Plastic": "Переработанный пластик",
    "Plutonium_Fuel_Unit": "Плутониевый топливный элемент",
    "Polymer_Resin_Recipe": "Полимерная смола (альт.)",
    "Iron_Wire": "Железная проволока",
    "Caterium_Wire": "Катерийная проволока",
    "Fused_Wire": "Сплавленная проволока",
    "Coated_Iron_Canister": "Железная канистра с покрытием",
    "Steel_Canister": "Стальная канистра",
    "Heat_Exchanger": "Теплообменник",
    "Crystal_Beacon": "Кварцевый радиомаяк",
    "Sloppy_Alumina": "Разжиженный глинозём",
    "Recycled_Rubber": "Переработанная резина",
    "Steel_Rotor": "Стальной ротор",
    "Copper_Rotor": "Медный ротор",
    "Fused_Quickwire": "Сплавленная сверхпроволока",
    "Cooling_Device": "Устройство охлаждения",
    "Silicon_High_Speed_Connector": "Кремниевый скоростной разъём",
    "Heat_Fused_Frame": "Термосплавный каркас",
    "Coke_Steel_Ingot": "Коксовый стальной слиток",
    "Compacted_Steel_Ingot": "Прессованный стальной слиток",
    "Solid_Steel_Ingot": "Прочный стальной слиток",
    "Quickwire_Stator": "Статор из сверхпроволоки",
    "OC_Supercomputer": "Мощный суперкомпьютер",
    "Super_State_Computer": "Разогнанный суперкомпьютер",
    "Polyester_Fabric": "Полиэстер",
    "Diluted_Fuel": "Разбавленное топливо",
    "Electric_Turbo_Motor": "Электрический турбомотор",
    "Turbo_Motor_With_Compressor": "Турбомотор с компрессором",
    "Heavy_Turbo_Fuel": "Тяжёлое турботопливо",
    "Turbo_Blend_Fuel": "Смешанное турботопливо",
    "Heavy_Flexible_Frame": "Тяжёлый гибкий каркас",
    "Heavy_Encased_Frame": "Тяжёлый железобетонный каркас",
    "Biocoal": "Биоуголь",
    "Charcoal": "Древесный уголь",
    "Coal_Briquette_Recipe": "Угольный брикет (альт.)",
    "Plastic_Smart_Plating": "Пластиковая умная обшивка",
    "Flexible_Framework": "Гибкий каркас",
    "Uranium_Fuel_Unit": "Урановый топливный элемент",
    "Stitched_Iron_Plate": "Прошитая железная пластина",
    "Bolted_Iron_Plate": "Сборная железная пластина",
    "Adhered_Iron_Plate": "Скреплённая железная пластина",
    "Fine_Black_Powder": "Измельчённый чёрный порох",
    "Electromagnetic_Connection_Rod": "Электромагнитный соединяющий стержень",
}

# Обратный словарь: русское название -> код продукта
RU_TO_CODE: Dict[str, str] = {v: k for k, v in RU_PRODUCT.items()}

# Мощности зданий (МВт)
BUILDING_POWER: Dict[str, float] = {
    "Smelter": 4,
    "Constructor": 4,
    "Assembler": 15,
    "Manufacturer": 55,
    "Refinery": 30,
    "Foundry": 16,
    "Blender": 75,
    "Particle_Accelerator": 250,
    "Quantum_Encoder": 100,
    "Miner": 0,
    "Water_Extractor": 0,
    "Oil_Extractor": 0
}


# ---------- Модели данных ----------
@dataclass
class Recipe:
    """Представление одного рецепта."""
    id: int
    code: str
    product: str
    ingredients: Dict[str, float]  # {ингредиент: количество_за_цикл}
    cycle_time: float  # секунды
    items_per_cycle: float  # выход за цикл
    building: str  # тип здания
    is_alternate: bool = False

    @property
    def rate_per_min(self) -> float:
        """Скорость производства в ед/мин."""
        return self.items_per_cycle * 60 / self.cycle_time if self.cycle_time > 0 else 0

    @property
    def power_mw(self) -> float:
        """Потребляемая мощность здания (из словаря)."""
        return BUILDING_POWER.get(self.building, 0)


@dataclass
class Plan:
    """План производства 1 ед/мин продукта."""
    product: str
    recipe: Optional[Recipe]
    raw_materials: Dict[str, float] = field(default_factory=dict)
    total_power: float = 0.0
    sub_plans: Dict[str, List['Plan']] = field(default_factory=dict)
    building_counts: Dict[str, float] = field(default_factory=dict)
    byproducts: Dict[str, float] = field(default_factory=dict)

    @property
    def total_raw_amount(self) -> float:
        """Суммарное количество всех сырьевых ресурсов (для сравнения)."""
        return sum(self.raw_materials.values())


# ---------- Инициализация рецептов ----------
def init_recipes() -> List[Recipe]:
    """Создаёт список всех рецептов игры из статического набора данных."""
    raw_data = [
        (1, "Standard_Iron_Ore", "Iron_Ore", {}, 0, 0, "Miner", False),
        (2, "Standard_Copper_Ore", "Copper_Ore", {}, 0, 0, "Miner", False),
        (3, "Standard_Limestone", "Limestone", {}, 0, 0, "Miner", False),
        (4, "Standard_Coal", "Coal", {}, 0, 0, "Miner", False),
        (5, "Standard_Crude_Oil", "Crude_Oil", {}, 0, 0, "Oil_Extractor", False),
        (6, "Standard_Water", "Water", {}, 0, 0, "Water_Extractor", False),
        (7, "Standard_SAM", "SAM", {}, 0, 0, "Miner", False),
        # Стандартные рецепты
        (8, "Standard_Iron_Ingot", "Iron_Ingot", {"Iron_Ore": 1}, 2, 1, "Smelter", False),
        (9, "Standard_Copper_Ingot", "Copper_Ingot", {"Copper_Ore": 1}, 2, 1, "Smelter", False),
        (10, "Standard_Caterium_Ingot", "Caterium_Ingot", {"Caterium_Ore": 1}, 4, 1, "Smelter", False),
        (11, "Standard_Concrete", "Concrete", {"Limestone": 3}, 4, 1, "Constructor", False),
        (12, "Standard_Iron_Plate", "Iron_Plate", {"Iron_Ingot": 3}, 6, 2, "Constructor", False),
        (13, "Standard_Iron_Rod", "Iron_Rod", {"Iron_Ingot": 1}, 4, 1, "Constructor", False),
        (14, "Standard_Screw", "Screw", {"Iron_Rod": 1}, 6, 4, "Constructor", False),
        (15, "Standard_Wire", "Wire", {"Copper_Ingot": 1}, 4, 2, "Constructor", False),
        (16, "Standard_Cable", "Cable", {"Wire": 2}, 2, 1, "Constructor", False),
        (17, "Standard_Quickwire", "Quickwire", {"Caterium_Ingot": 1}, 5, 5, "Constructor", False),
        (18, "Standard_Steel_Beam", "Steel_Beam", {"Steel_Ingot": 4}, 4, 1, "Constructor", False),
        (19, "Standard_Steel_Pipe", "Steel_Pipe", {"Steel_Ingot": 3}, 6, 2, "Constructor", False),
        (20, "Standard_Copper_Sheet", "Copper_Sheet", {"Copper_Ingot": 2}, 6, 2, "Constructor", False),
        (21, "Standard_Quartz_Crystal", "Quartz_Crystal", {"Raw_Quartz": 3}, 8, 2, "Constructor", False),
        (22, "Standard_Silica", "Silica", {"Raw_Quartz": 3}, 8, 2, "Constructor", False),
        (23, "Standard_Aluminum_Casing", "Aluminum_Casing", {"Aluminum_Ingot": 3}, 4, 2, "Constructor", False),
        (24, "Standard_Copper_Powder", "Copper_Powder", {"Copper_Ingot": 30}, 6, 5, "Constructor", False),
        (25, "Standard_Ficsite_Ingot", "Ficsite_Ingot", {"SAM": 2, "Water": 2}, 4, 2, "Smelter", False),
        (26, "Standard_Ficsite_Trigon", "Ficsite_Trigon", {"Ficsite_Ingot": 2}, 6, 1, "Constructor", False),
        # Assemblers
        (27, "Standard_Reinforced_Iron_Plate", "Reinforced_Iron_Plate", {"Iron_Plate": 2, "Screw": 4}, 12, 1,
         "Assembler", False),
        (28, "Standard_Rotor", "Rotor", {"Iron_Rod": 2, "Screw": 2}, 15, 1, "Assembler", False),
        (29, "Standard_Modular_Frame", "Modular_Frame", {"Reinforced_Iron_Plate": 2, "Iron_Rod": 4}, 60, 2, "Assembler",
         False),
        (30, "Standard_Motor", "Motor", {"Rotor": 2, "Stator": 2}, 12, 2, "Assembler", False),
        (31, "Standard_Stator", "Stator", {"Steel_Pipe": 3, "Wire": 4}, 12, 1, "Assembler", False),
        (32, "Standard_Encased_Industrial_Beam", "Encased_Industrial_Beam", {"Steel_Beam": 1, "Concrete": 2}, 10, 1,
         "Assembler", False),
        (33, "Standard_Circuit_Board", "Circuit_Board", {"Copper_Sheet": 2, "Plastic": 2}, 8, 1, "Assembler", False),
        (34, "Standard_Automated_Wiring", "Automated_Wiring", {"Stator": 1, "Cable": 20}, 96, 1, "Assembler", False),
        (35, "Standard_Smart_Plating", "Smart_Plating", {"Reinforced_Iron_Plate": 1, "Rotor": 1}, 30, 1, "Assembler",
         False),
        (36, "Standard_Versatile_Framework", "Versatile_Framework", {"Steel_Beam": 2, "Modular_Frame": 4}, 24, 2,
         "Assembler", False),
        (37, "Standard_Alclad_Aluminum_Sheet", "Alclad_Aluminum_Sheet", {"Aluminum_Ingot": 3, "Copper_Ingot": 1}, 6, 2,
         "Assembler", False),
        # Производители
        (38, "Standard_Crystal_Oscillator", "Crystal_Oscillator", {"Quartz_Crystal": 2, "Cable": 1}, 120, 2,
         "Manufacturer", False),
        (39, "Standard_Computer", "Computer", {"Circuit_Board": 1, "Cable": 2, "Plastic": 2}, 24, 1, "Manufacturer",
         False),
        (40, "Standard_High_Speed_Connector", "High_Speed_Connector", {"Cable": 2, "Circuit_Board": 2, "Plastic": 2},
         16, 1, "Manufacturer", False),
        (41, "Standard_Electromagnetic_Control_Rod", "Electromagnetic_Control_Rod",
         {"Stator": 3, "High_Speed_Connector": 2}, 30, 2, "Assembler", False),
        (42, "Standard_Heavy_Modular_Frame", "Heavy_Modular_Frame",
         {"Modular_Frame": 5, "Steel_Pipe": 4, "Concrete": 2}, 30, 1, "Manufacturer", False),
        (43, "Standard_Battery", "Battery", {"Sulfur": 4, "Alclad_Aluminum_Sheet": 4, "Wire": 1}, 3, 1, "Manufacturer",
         False),
        (44, "Standard_Modular_Engine", "Modular_Engine", {"Motor": 2, "Rubber": 15, "Smart_Plating": 2}, 60, 1,
         "Manufacturer", False),
        (45, "Standard_Adaptive_Control_Unit", "Adaptive_Control_Unit",
         {"Automated_Wiring": 2, "Circuit_Board": 2, "Heavy_Modular_Frame": 1}, 60, 1, "Manufacturer", False),
        (46, "Standard_Radio_Control_Unit", "Radio_Control_Unit", {"Computer": 1, "Crystal_Oscillator": 1, "Cable": 10},
         24, 1, "Manufacturer", False),
        (47, "Standard_Fused_Modular_Frame", "Fused_Modular_Frame", {"Heavy_Modular_Frame": 1, "Aluminum_Casing": 5},
         60, 1, "Manufacturer", False),
        (48, "Standard_Pressure_Conversion_Cube", "Pressure_Conversion_Cube",
         {"Aluminum_Casing": 10, "Fused_Modular_Frame": 10, "Radio_Control_Unit": 10}, 120, 1, "Manufacturer", False),
        (49, "Standard_Thermal_Propulsion_Rocket", "Thermal_Propulsion_Rocket",
         {"Modular_Engine": 2, "Turbo_Motor": 2, "Cooling_System": 5, "Fused_Modular_Frame": 2}, 120, 1, "Manufacturer",
         False),
        (50, "Standard_Singularity_Cell", "Singularity_Cell",
         {"Nuclear_Pasta": 1, "Dark_Matter_Crystal": 20, "Iron_Plate": 100, "Concrete": 200}, 60, 10, "Manufacturer",
         False),
        (51, "Standard_Superposition_Oscillator", "Superposition_Oscillator",
         {"Crystal_Oscillator": 2, "Computer": 2, "High_Speed_Connector": 2, "Dark_Matter_Crystal": 5}, 120, 1,
         "Manufacturer", False),
        (52, "Standard_Ballistic_Warp_Drive", "Ballistic_Warp_Drive",
         {"Thermal_Propulsion_Rocket": 1, "Singularity_Cell": 5, "Superposition_Oscillator": 2,
          "Dark_Matter_Crystal": 40}, 120, 1, "Manufacturer", False),
        (53, "Standard_Neural-Quantum_Processor", "Neural-Quantum_Processor",
         {"Supercomputer": 5, "Radio_Control_Unit": 5, "High_Speed_Connector": 10}, 120, 1, "Manufacturer", False),
        # Нефтепереработчики
        (54, "Standard_Plastic", "Plastic", {"Crude_Oil": 3}, 6, 2, "Refinery", False),
        (55, "Standard_Rubber", "Rubber", {"Crude_Oil": 3}, 6, 2, "Refinery", False),
        (56, "Standard_Fuel", "Fuel", {"Crude_Oil": 6}, 6, 4, "Refinery", False),
        (57, "Standard_Heavy_Oil_Residue", "Heavy_Oil_Residue", {"Crude_Oil": 3}, 6, 4, "Refinery", False),
        (58, "Standard_Polymer_Resin", "Polymer_Resin", {"Crude_Oil": 2}, 6, 2, "Refinery", False),
        (59, "Standard_Alumina_Solution", "Alumina_Solution", {"Bauxite": 2, "Water": 2}, 6, 2, "Refinery", False),
        (60, "Standard_Aluminum_Scrap", "Aluminum_Scrap", {"Alumina_Solution": 2, "Coal": 1}, 1, 1, "Refinery", False),
        # Печи
        (61, "Standard_Steel_Ingot", "Steel_Ingot", {"Iron_Ore": 3, "Coal": 3}, 4, 1, "Foundry", False),
        (62, "Standard_Aluminum_Ingot", "Aluminum_Ingot", {"Aluminum_Scrap": 1, "Silica": 1}, 4, 2, "Foundry", False),
        # Квантовые шифраторы
        (63, "Standard_Dark_Matter_Residue", "Dark_Matter_Residue", {"SAM": 1}, 10, 1, "Quantum_Encoder", False),
        (64, "Standard_Dark_Matter_Crystal", "Dark_Matter_Crystal", {"Dark_Matter_Residue": 1}, 10, 1,
         "Quantum_Encoder", False),
        (65, "Standard_Nuclear_Pasta", "Nuclear_Pasta", {"Copper_Powder": 2, "Pressure_Conversion_Cube": 1}, 120, 1,
         "Quantum_Encoder", False),
        (66, "Standard_Excited_Photonic_Matter", "Excited_Photonic_Matter", {"Dark_Matter_Crystal": 10, "SAM": 10}, 120,
         10, "Quantum_Encoder", False),
        # Смеситель
        (67, "Standard_Biochemical_Sculptor", "Biochemical_Sculptor",
         {"Assembly_Director_System": 2, "Ficsite_Trigon": 80, "Water": 20}, 120, 1, "Blender", False),
        (68, "Standard_AI_Expansion_Server", "AI_Expansion_Server",
         {"Excited_Photonic_Matter": 25, "Superposition_Oscillator": 2, "Neural-Quantum_Processor": 2,
          "Magnetic_Field_Generator": 1}, 15, 1, "Quantum_Encoder", False),
        # Дополнительные стандартные
        (69, "Standard_Assembly_Director_System", "Assembly_Director_System",
         {"Adaptive_Control_Unit": 2, "Supercomputer": 2}, 60, 1, "Manufacturer", False),
        (70, "Standard_Magnetic_Field_Generator", "Magnetic_Field_Generator",
         {"Electromagnetic_Control_Rod": 10, "Battery": 10, "Alclad_Aluminum_Sheet": 10}, 60, 1, "Manufacturer", False),
        # === Альтернативные рецепты ===
        (101, "Automated_Speed_Wiring", "Automated_Wiring", {"Rotor": 2, "Stator": 2, "Cable": 20, "Iron_Plate": 2}, 32,
         1, "Assembler", True),
        (102, "Classic_Battery", "Battery", {"Alclad_Aluminum_Sheet": 4, "Wire": 6, "Sulfur": 1}, 8, 2, "Manufacturer",
         True),
        (103, "Alclad_Casing", "Aluminum_Casing", {"Aluminum_Ingot": 8, "Copper_Ingot": 2}, 8, 3, "Constructor", True),
        (104, "Electrode_Aluminum_Scrap", "Aluminum_Scrap", {"Alumina_Solution": 2, "Coal": 1}, 1, 1, "Refinery", True),
        (105, "Instant_Scrap", "Aluminum_Scrap", {"Bauxite": 15, "Coal": 10, "Sulfuric_Acid": 5}, 6, 3, "Refinery",
         True),
        (106, "Pure_Aluminum_Ingot", "Aluminum_Ingot", {"Aluminum_Scrap": 2}, 2, 1, "Smelter", True),
        (107, "Fine_Concrete", "Concrete", {"Silica": 3, "Limestone": 1}, 4, 2, "Constructor", True),
        (108, "Rubber_Concrete", "Concrete", {"Limestone": 10, "Rubber": 2}, 6, 3, "Assembler", True),
        (109, "Wet_Concrete", "Concrete", {"Limestone": 6, "Water": 5}, 3, 4, "Refinery", True),
        (110, "Radio_Control_System", "Radio_Control_Unit",
         {"Crystal_Oscillator": 1, "Cable": 10, "Aluminum_Casing": 2}, 40, 1, "Manufacturer", True),
        (111, "Radio_Connection_Unit", "Radio_Control_Unit", {"Crystal_Oscillator": 2, "Computer": 1, "Cable": 10}, 16,
         1, "Manufacturer", True),
        (112, "Cast_Screw", "Screw", {"Iron_Ingot": 1}, 4, 5, "Constructor", True),
        (113, "Steel_Screw", "Screw", {"Steel_Beam": 1}, 2, 13, "Constructor", True),
        (114, "Steel_Coated_Plate", "Iron_Plate", {"Steel_Ingot": 2, "Plastic": 2}, 6, 3, "Constructor", True),
        (115, "Coated_Iron_Plate", "Iron_Plate", {"Iron_Ingot": 2, "Plastic": 2}, 6, 3, "Constructor", True),
        (116, "Steel_Rod", "Iron_Rod", {"Steel_Ingot": 1}, 4, 4, "Constructor", True),
        (117, "Iron_Alloy_Ingot", "Iron_Ingot", {"Iron_Ore": 2, "Copper_Ore": 2}, 6, 3, "Foundry", True),
        (118, "Pure_Iron_Ingot", "Iron_Ingot", {"Iron_Ore": 7, "Water": 4}, 12, 13, "Refinery", True),
        (119, "Encased_Industrial_Pipe", "Encased_Industrial_Beam", {"Steel_Pipe": 4, "Concrete": 10}, 18, 1,
         "Assembler", True),
        (120, "Rubber_Cable", "Cable", {"Wire": 3, "Rubber": 2}, 6, 3, "Assembler", True),
        (121, "Insulated_Cable", "Cable", {"Quickwire": 2, "Rubber": 1}, 4, 5, "Assembler", True),
        (122, "Superconducting_Cable", "Cable", {"Quickwire": 1, "Iron_Plate": 2}, 8, 2, "Manufacturer", True),
        (123, "Diluted_Packaged_Fuel", "Packaged_Fuel", {"Heavy_Oil_Residue": 1, "Empty_Canister": 1}, 2, 2, "Refinery",
         True),
        (124, "Pure_Caterium_Ingot", "Caterium_Ingot", {"Caterium_Ore": 2, "Water": 2}, 5, 1, "Refinery", True),
        (125, "Pure_Quartz_Crystal", "Quartz_Crystal", {"Raw_Quartz": 9, "Water": 5}, 8, 7, "Refinery", True),
        (126, "Insulated_Crystal_Oscillator", "Crystal_Oscillator", {"Quartz_Crystal": 1, "Iron_Plate": 2, "Cable": 1},
         32, 1, "Manufacturer", True),
        (127, "Caterium_Computer", "Computer", {"Caterium_Circuit_Board": 1, "Wire": 3, "Rubber": 2}, 16, 1,
         "Manufacturer", True),
        (128, "Crystal_Computer", "Computer", {"Crystal_Oscillator": 2, "Circuit_Board": 2, "Cable": 4}, 64, 3,
         "Manufacturer", True),
        (129, "Cheap_Silica", "Silica", {"Raw_Quartz": 3, "Limestone": 1}, 4, 5, "Assembler", True),
        (130, "Steamed_Copper_Sheet", "Copper_Sheet", {"Copper_Ingot": 3, "Water": 3}, 8, 3, "Refinery", True),
        (131, "Pure_Copper_Ingot", "Copper_Ingot", {"Copper_Ore": 6, "Water": 4}, 24, 15, "Refinery", True),
        (132, "Copper_Alloy_Ingot", "Copper_Ingot", {"Copper_Ore": 10, "Iron_Ore": 5}, 6, 10, "Foundry", True),
        (133, "Hardened_Frame", "Modular_Frame", {"Iron_Rod": 4, "Iron_Plate": 4, "Concrete": 2}, 24, 1, "Assembler",
         True),
        (134, "Assembled_Modular_Frame", "Modular_Frame", {"Iron_Plate": 2, "Screw": 10}, 24, 2, "Assembler", True),
        (135, "Precision_Motor", "Motor", {"Rotor": 2, "Stator": 2, "Crystal_Oscillator": 1}, 24, 2, "Manufacturer",
         True),
        (136, "Electric_Motor", "Motor", {"Rotor": 1, "Stator": 1, "Caterium_Circuit_Board": 2}, 24, 2, "Manufacturer",
         True),
        (137, "Fertile_Uranium", "Non_fissile_Uranium", {"Uranium": 5, "Crude_Oil": 5, "Sulfur": 2}, 12, 20, "Blender",
         True),
        (138, "Instant_Plutonium_Cell", "Encased_Plutonium_Cell",
         {"Plutonium_Pellet": 25, "Aluminum_Casing": 10, "Non_fissile_Uranium": 5}, 60, 10, "Particle_Accelerator",
         True),
        (139, "Infused_Uranium_Cell", "Encased_Uranium_Cell", {"Uranium_Cell": 10, "Sulfur": 2, "Silica": 2}, 12, 4,
         "Manufacturer", True),
        (140, "Automated_Miner", "Portable_Miner", {"Iron_Plate": 2, "Cable": 4, "Modular_Frame": 2}, 120, 1,
         "Assembler", True),
        (141, "Caterium_Circuit_Board", "Caterium_Circuit_Board",
         {"Caterium_Ingot": 3, "Copper_Sheet": 2, "Plastic": 1}, 24, 3, "Assembler", True),
        (142, "Silicon_Circuit_Board", "Circuit_Board", {"Copper_Sheet": 2, "Silica": 2, "Plastic": 2}, 24, 5,
         "Assembler", True),
        (143, "Electrode_Circuit_Board", "Circuit_Board", {"Rubber": 1, "Copper_Sheet": 2}, 12, 1, "Assembler", True),
        (144, "Recycled_Plastic", "Plastic", {"Rubber": 6, "Fuel": 6}, 12, 12, "Refinery", True),
        (145, "Plutonium_Fuel_Unit", "Plutonium_Fuel_Rod",
         {"Non_fissile_Uranium": 2, "Uranium_Cell": 1, "Steel_Beam": 5, "Aluminum_Casing": 10}, 120, 1, "Manufacturer",
         True),
        (146, "Polymer_Resin_Recipe", "Polymer_Resin", {"Crude_Oil": 6}, 6, 13, "Refinery", True),
        (147, "Iron_Wire", "Wire", {"Iron_Ingot": 1}, 4, 3, "Constructor", True),
        (148, "Caterium_Wire", "Wire", {"Caterium_Ingot": 1}, 1, 4, "Constructor", True),
        (149, "Fused_Wire", "Wire", {"Copper_Ingot": 2, "Caterium_Ingot": 1}, 8, 9, "Assembler", True),
        (150, "Coated_Iron_Canister", "Empty_Canister", {"Iron_Plate": 2, "Copper_Sheet": 2}, 8, 4, "Assembler", True),
        (151, "Steel_Canister", "Empty_Canister", {"Steel_Ingot": 2}, 4, 2, "Constructor", True),
        (152, "Heat_Exchanger", "Heat_Sink", {"Aluminum_Casing": 3, "Copper_Sheet": 3, "Wire": 5}, 12, 2, "Assembler",
         True),
        (153, "Crystal_Beacon", "Beacon", {"Steel_Beam": 4, "Quartz_Crystal": 4, "Crystal_Oscillator": 1}, 24, 2,
         "Manufacturer", True),
        (154, "Sloppy_Alumina", "Alumina_Solution", {"Bauxite": 12, "Water": 8}, 6, 12, "Refinery", True),
        (155, "Recycled_Rubber", "Rubber", {"Plastic": 6, "Fuel": 6}, 12, 12, "Refinery", True),
        (156, "Steel_Rotor", "Rotor", {"Steel_Pipe": 2, "Wire": 6}, 24, 2, "Assembler", True),
        (157, "Copper_Rotor", "Rotor", {"Copper_Sheet": 3, "Screw": 2}, 12, 3, "Assembler", True),
        (158, "Fused_Quickwire", "Quickwire", {"Caterium_Ingot": 1, "Copper_Ingot": 1}, 8, 12, "Assembler", True),
        (159, "Cooling_Device", "Cooling_System", {"Heat_Sink": 5, "Motor": 2, "Rubber": 2}, 32, 1, "Manufacturer",
         True),
        (160, "Silicon_High_Speed_Connector", "High_Speed_Connector",
         {"Silica": 2, "Cable": 2, "Caterium_Circuit_Board": 2}, 40, 3, "Manufacturer", True),
        (161, "Heat_Fused_Frame", "Fused_Modular_Frame", {"Aluminum_Casing": 10, "Modular_Frame": 10, "Steel_Ingot": 5},
         60, 1, "Manufacturer", True),
        (162, "Coke_Steel_Ingot", "Steel_Ingot", {"Iron_Ore": 10, "Coal": 2}, 6, 10, "Foundry", True),
        (163, "Compacted_Steel_Ingot", "Steel_Ingot", {"Iron_Ore": 2, "Coal": 1, "Sulfur": 1}, 16, 2, "Foundry", True),
        (164, "Solid_Steel_Ingot", "Steel_Ingot", {"Iron_Ingot": 2, "Coal": 2}, 4, 2, "Foundry", True),
        (165, "Quickwire_Stator", "Stator", {"Steel_Pipe": 3, "Quickwire": 4}, 12, 2, "Assembler", True),
        (166, "OC_Supercomputer", "Supercomputer",
         {"Computer": 1, "Crystal_Oscillator": 2, "Caterium_Circuit_Board": 2}, 20, 1, "Manufacturer", True),
        (167, "Super_State_Computer", "Supercomputer", {"Computer": 2, "Crystal_Oscillator": 2, "Quickwire": 20}, 32, 2,
         "Manufacturer", True),
        (168, "Polyester_Fabric", "Fabric", {"Polymer_Resin": 1, "Water": 2}, 4, 1, "Refinery", True),
        (169, "Diluted_Fuel", "Fuel", {"Heavy_Oil_Residue": 5, "Water": 10}, 6, 10, "Blender", True),
        (170, "Electric_Turbo_Motor", "Turbo_Motor", {"Motor": 2, "Crystal_Oscillator": 2, "Computer": 2}, 32, 1,
         "Manufacturer", True),
        (171, "Turbo_Motor_With_Compressor", "Turbo_Motor", {"Motor": 3, "Heat_Sink": 2, "Crystal_Oscillator": 2}, 32,
         1, "Manufacturer", True),
        (172, "Heavy_Turbo_Fuel", "Turbo_Fuel", {"Fuel": 5, "Heavy_Oil_Residue": 4, "Sulfur": 4}, 8, 3, "Refinery",
         True),
        (173, "Turbo_Blend_Fuel", "Turbo_Fuel", {"Fuel": 2, "Heavy_Oil_Residue": 2, "Sulfur": 2, "Petroleum_Coke": 2},
         8, 3, "Refinery", True),
        (174, "Heavy_Flexible_Frame", "Heavy_Modular_Frame", {"Modular_Frame": 5, "Steel_Pipe": 2, "Rubber": 10}, 16, 1,
         "Manufacturer", True),
        (175, "Heavy_Encased_Frame", "Heavy_Modular_Frame", {"Modular_Frame": 4, "Concrete": 10, "Steel_Pipe": 5}, 24,
         1, "Manufacturer", True),
        (176, "Biocoal", "Coal", {"Biomass": 1}, 4, 2, "Constructor", True),
        (177, "Charcoal", "Coal", {"Wood": 1}, 2, 5, "Constructor", True),
        (178, "Coal_Briquette_Recipe", "Coal_Briquette", {"Coal": 5, "Sulfur": 5}, 8, 5, "Assembler", True),
        (179, "Plastic_Smart_Plating", "Smart_Plating", {"Iron_Plate": 2, "Plastic": 2, "Cable": 2}, 20, 1,
         "Manufacturer", True),
        (180, "Flexible_Framework", "Versatile_Framework", {"Modular_Frame": 2, "Steel_Pipe": 2, "Rubber": 2}, 16, 2,
         "Manufacturer", True),
        (181, "Uranium_Fuel_Unit", "Uranium_Fuel_Rod",
         {"Non_fissile_Uranium": 5, "Uranium_Cell": 2, "Steel_Beam": 4, "Crystal_Oscillator": 2}, 120, 1,
         "Manufacturer", True),
        (182, "Stitched_Iron_Plate", "Reinforced_Iron_Plate", {"Iron_Plate": 4, "Wire": 2}, 16, 2, "Assembler", True),
        (183, "Bolted_Iron_Plate", "Reinforced_Iron_Plate", {"Iron_Plate": 2, "Screw": 10}, 12, 3, "Assembler", True),
        (184, "Adhered_Iron_Plate", "Reinforced_Iron_Plate", {"Iron_Plate": 2, "Rubber": 1}, 16, 1, "Assembler", True),
        (185, "Fine_Black_Powder", "Black_Powder", {"Sulfur": 2, "Coal": 1}, 8, 2, "Constructor", True),
        (186, "Electromagnetic_Connection_Rod", "Electromagnetic_Control_Rod",
         {"Stator": 2, "Crystal_Oscillator": 1, "Cable": 2}, 15, 2, "Assembler", True),
    ]
    recipes = []
    for rid, code, prod, ingr, ct, ipc, bld, alt in raw_data:
        recipes.append(Recipe(rid, code, prod, ingr, ct, ipc, bld, alt))
    return recipes


# Глобальные переменные с рецептами
ALL_RECIPES = init_recipes()
RECIPES_BY_PRODUCT: Dict[str, List[Recipe]] = {}
for r in ALL_RECIPES:
    RECIPES_BY_PRODUCT.setdefault(r.product, []).append(r)

RAW_RESOURCES = {
    "Iron_Ore", "Copper_Ore", "Limestone", "Coal", "Crude_Oil", "Water",
    "Raw_Quartz", "Caterium_Ore", "Sulfur", "Bauxite", "Uranium",
    "Nitrogen_Gas", "Biomass", "Wood", "SAM"
}
LIQUIDS = {"Water", "Crude_Oil", "Fuel", "Heavy_Oil_Residue", "Nitrogen_Gas"}

CYCLIC_ALT_CODES = {"Recycled_Plastic", "Recycled_Rubber"}

# ---------- Функции оптимизации ----------
memo: Dict[str, List[Plan]] = {}
progress_counter = 0
start_time = 0.0


def prune_plans(plans: List[Plan]) -> List[Plan]:
    """Оставляет только Парето-оптимальные планы (не доминируемые по сырью и мощности)."""
    if not plans:
        return plans
    plans.sort(key=lambda p: (p.total_raw_amount, p.total_power))
    pareto = []
    for p in plans:
        dominated = any(
            o.total_raw_amount <= p.total_raw_amount and o.total_power <= p.total_power
            for o in pareto
        )
        if not dominated:
            pareto.append(p)
            if len(pareto) >= MAX_PLANS_PER_RECIPE:
                break
    return pareto


def get_plans(product_code: str, allowed_alternates: Set[str], visited: Set[str] = None) -> List[Plan]:
    global progress_counter, start_time
    if visited is None:
        visited = set()
    if product_code in memo:
        return memo[product_code]
    if product_code in RAW_RESOURCES:
        p = Plan(product=product_code, recipe=None)
        p.raw_materials = {product_code: 1.0}
        memo[product_code] = [p]
        return [p]
    if product_code in visited:
        p = Plan(product=product_code, recipe=None)
        p.raw_materials = {product_code: 1.0}
        return [p]

    visited.add(product_code)
    recipes = [r for r in RECIPES_BY_PRODUCT.get(product_code, [])
               if not r.is_alternate or r.code in allowed_alternates]
    if not recipes:
        p = Plan(product=product_code, recipe=None)
        p.raw_materials = {product_code: 1.0}
        memo[product_code] = [p]
        return [p]

    all_plans = []
    for recipe in recipes:
        buildings = (recipe.cycle_time / 60) / recipe.items_per_cycle if recipe.items_per_cycle > 0 else 0
        power = buildings * recipe.power_mw

        ing_plans = {}
        possible = True
        for ing, amt in recipe.ingredients.items():
            rate = amt / recipe.items_per_cycle
            sub_plans = get_plans(ing, allowed_alternates, visited.copy())
            if not sub_plans:
                possible = False
                break
            ing_plans[ing] = (rate, sub_plans)
        if not possible:
            continue

        ing_names = list(ing_plans.keys())
        rates = [ing_plans[n][0] for n in ing_names]
        option_lists = [ing_plans[n][1] for n in ing_names]

        for combo in product(*option_lists):
            raw_mats = {}
            total_power = power
            bld_counts = {recipe.building: buildings}
            sub_dict = {}
            byproducts = {}
            for i, ing in enumerate(ing_names):
                sub = combo[i]
                rate = rates[i]
                for res, amt in sub.raw_materials.items():
                    raw_mats[res] = raw_mats.get(res, 0) + amt * rate
                total_power += sub.total_power * rate
                for bld, cnt in sub.building_counts.items():
                    bld_counts[bld] = bld_counts.get(bld, 0) + cnt * rate
                for bp, amt in sub.byproducts.items():
                    byproducts[bp] = byproducts.get(bp, 0) + amt * rate
                sub_dict[ing] = [sub]
            plan = Plan(product=product_code, recipe=recipe, raw_materials=raw_mats,
                        total_power=total_power, sub_plans=sub_dict,
                        building_counts=bld_counts, byproducts=byproducts)
            all_plans.append(plan)
            progress_counter += 1
            if progress_counter % PROGRESS_INTERVAL == 0:
                elapsed = time.time() - start_time if start_time else 0
                print(f"\r  Планов сгенерировано: {progress_counter} (прошло {elapsed:.1f} с)", end="")

    pareto = prune_plans(all_plans)
    memo[product_code] = pareto
    return pareto


def select_best(plans: List[Plan], criterion: str) -> Plan:
    if criterion == "production":
        return min(plans, key=lambda p: p.total_raw_amount)
    elif criterion == "energy":
        return min(plans, key=lambda p: p.total_power)
    elif criterion == "balanced":
        raw_vals = [p.total_raw_amount for p in plans]
        pow_vals = [p.total_power for p in plans]
        avg_raw = sum(raw_vals) / len(raw_vals)
        avg_pow = sum(pow_vals) / len(pow_vals)
        std_raw = (sum((x - avg_raw) ** 2 for x in raw_vals) / len(raw_vals)) ** 0.5 or 1
        std_pow = (sum((x - avg_pow) ** 2 for x in pow_vals) / len(pow_vals)) ** 0.5 or 1
        return min(plans, key=lambda p: (p.total_raw_amount - avg_raw) / std_raw + (p.total_power - avg_pow) / std_pow)
    else:
        raise ValueError(f"Неизвестный критерий: {criterion}")


# ---------- Вывод ----------
def print_plan_tree(plan: Plan, scale: float = 1.0, indent: int = 0) -> None:
    if indent > PRINT_DEPTH:
        print("  " * indent + "...")
        return
    prefix = "  " * indent
    product_name = RU_PRODUCT.get(plan.product, plan.product)
    if plan.recipe is None:
        print(f"{prefix}→ {product_name} (исходный ресурс)")
        return
    recipe_name = RU_RECIPE.get(plan.recipe.code, plan.recipe.code)
    building = RU_BUILDING.get(plan.recipe.building, plan.recipe.building)
    buildings = plan.building_counts.get(plan.recipe.building, 0) * scale
    print(f"{prefix}→ {product_name} — {recipe_name} ({building} × {buildings:.2f})")
    for ing, sublist in plan.sub_plans.items():
        ing_name = RU_PRODUCT.get(ing, ing)
        print(f"{prefix}  [{ing_name}]")
        for sub in sublist:
            print_plan_tree(sub, scale, indent + 2)


# ---------- Интерфейс ----------
def main():
    global progress_counter, start_time
    print("=" * 70)
    print("Оптимизатор производства Satisfactory (v7)")
    print("=" * 70)
    parts = [
        ("Smart_Plating", "Умная обшивка"),
        ("Versatile_Framework", "Универсальный каркас"),
        ("Automated_Wiring", "Автопроводка"),
        ("Modular_Engine", "Модульный двигатель"),
        ("Adaptive_Control_Unit", "Адаптивный блок управления"),
        ("Ballistic_Warp_Drive", "Баллистический варп-двигатель"),
        ("Biochemical_Sculptor", "Биохимический скульптор"),
        ("AI_Expansion_Server", "Сервер расширения ИИ"),
    ]
    print("Доступные детали:")
    for i, (_, name) in enumerate(parts, 1):
        print(f"  {i}. {name}")
    choice = input("Введите название или номер детали: ").strip()
    product_code = None
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(parts):
            product_code = parts[idx][0]
    else:
        product_code = RU_TO_CODE.get(choice)
    if product_code is None:
        print("Деталь не найдена.")
        return

    try:
        rate = float(input("Желаемая скорость (ед/мин): "))
        if rate <= 0:
            raise ValueError
    except ValueError:
        print("Скорость должна быть положительным числом.")
        return

    print("\nКритерий оптимизации:")
    print("1 - Эффективность (минимум сырья)")
    print("2 - Эконом (минимум энергии)")
    print("3 - Сбалансированный")
    crit_choice = input("Ваш выбор: ").strip()
    if crit_choice == "1":
        criterion = "production"
    elif crit_choice == "2":
        criterion = "energy"
    elif crit_choice == "3":
        criterion = "balanced"
    else:
        print("Неверный выбор критерия.")
        return

    allowed_alt_codes: Set[str] = set()
    while True:
        print("\nУправление альтернативными рецептами:")
        print("Введите 'list' для списка, 'add' для добавления по номерам, 'all' для всех, 'calc' для расчёта")
        cmd = input("> ").strip().lower()
        if cmd == "calc":
            break
        if cmd == "list":
            alt_recipes = [r for r in ALL_RECIPES if r.is_alternate]
            for r in alt_recipes:
                product_name = RU_PRODUCT.get(r.product, r.product)
                print(f"{r.id:3}. {product_name} - {RU_RECIPE.get(r.code, r.code)}")
            continue
        if cmd == "all":
            allowed_alt_codes = {r.code for r in ALL_RECIPES if r.is_alternate}
            removed = allowed_alt_codes & CYCLIC_ALT_CODES
            if removed:
                print(f"Внимание: рецепты {', '.join(removed)} исключены, так как вызывают циклы.")
                allowed_alt_codes -= CYCLIC_ALT_CODES
            print("Добавлены все безопасные альтернативные рецепты.")
            break
        if cmd.startswith("add"):
            nums = input("Введите номера через запятую: ")
            for s in nums.split(","):
                s = s.strip()
                if s.isdigit():
                    rid = int(s)
                    recipe = next((r for r in ALL_RECIPES if r.id == rid and r.is_alternate), None)
                    if recipe:
                        if recipe.code in CYCLIC_ALT_CODES:
                            print(
                                f"Рецепт {recipe.code} циклический и может вызвать ошибки. Добавлен, но будьте осторожны.")
                        allowed_alt_codes.add(recipe.code)
            print("Текущие открытые альтернативы:")
            for code in allowed_alt_codes:
                print(f"  {RU_RECIPE.get(code, code)}")
            if input("Введите 'calc' для расчёта или Enter для продолжения: ").strip() == "calc":
                break
            continue
        for s in cmd.split(","):
            s = s.strip()
            if s.isdigit():
                rid = int(s)
                recipe = next((r for r in ALL_RECIPES if r.id == rid and r.is_alternate), None)
                if recipe:
                    allowed_alt_codes.add(recipe.code)
        print("Текущие открытые альтернативы:")
        for code in allowed_alt_codes:
            print(f"  {RU_RECIPE.get(code, code)}")
        if input("Введите 'calc' для расчёта или Enter для продолжения: ").strip() == "calc":
            break

    memo.clear()
    progress_counter = 0
    start_time = time.time()
    print("\nРасчёт запущен...")
    plans = get_plans(product_code, allowed_alt_codes)
    elapsed = time.time() - start_time
    print(f"\rРасчёт завершён за {elapsed:.1f} секунд, всего планов: {progress_counter}")
    if not plans:
        print("Производство невозможно с текущими рецептами.")
        return
    best = select_best(plans, criterion)
    scaled = Plan(
        product=best.product,
        recipe=best.recipe,
        raw_materials={k: v * rate for k, v in best.raw_materials.items()},
        total_power=best.total_power * rate,
        sub_plans=best.sub_plans,
        building_counts={k: v * rate for k, v in best.building_counts.items()},
        byproducts={k: v * rate for k, v in best.byproducts.items()}
    )

    print("\n======= РЕЗУЛЬТАТ =======")
    print(f"Продукт: {RU_PRODUCT[product_code]} x{rate}/мин")
    print(f"Критерий: {criterion}")
    print("\n--- Сырьё (в минуту) ---")
    ores = {k: v for k, v in scaled.raw_materials.items() if k not in LIQUIDS}
    liquids = {k: v for k, v in scaled.raw_materials.items() if k in LIQUIDS}
    if ores:
        print("Руды/твёрдые:")
        for k, v in sorted(ores.items()):
            print(f"  {RU_PRODUCT.get(k, k)}: {v:.2f}")
    if liquids:
        print("Жидкости/газы:")
        for k, v in sorted(liquids.items()):
            print(f"  {RU_PRODUCT.get(k, k)}: {v:.2f}")
    print("\n--- Фабрики ---")
    for bld, cnt in sorted(scaled.building_counts.items(), key=lambda x: x[0]):
        if cnt > 0:
            print(f"  {RU_BUILDING.get(bld, bld)}: {cnt:.2f}")
    print(f"\nОбщая мощность: {scaled.total_power:.2f} МВт")

    if scaled.byproducts:
        print("\n--- Побочные продукты (избыток) ---")
        for bp, amt in scaled.byproducts.items():
            print(f"  {RU_PRODUCT.get(bp, bp)}: {amt:.2f}")
    else:
        print("Побочные продукты отсутствуют.")
    print(f"\n--- Цепочка производства (до глубины {PRINT_DEPTH}) ---")
    print_plan_tree(best, scale=1.0)
    print("\n" + "=" * 70)
    print("Расчёт завершён.")
    input("Нажмите Enter, чтобы продолжить...")


if __name__ == "__main__":
    while True:
        main()
        again = input("\nПосчитать ещё раз? (y/n): ").strip().lower()
        if again != 'y':
            print("До свидания!")
            break
