from sqlalchemy.orm import Session
import random

from app.database import engine, Base, SessionLocal
from app.models import (
    Manufacturer,
    VehicleModel,
    BodyPart,
    Material,
    MaterialApplication,
    ApplicationStatus,
    MaterialCategory,
    Supplier,
    MaterialSupplierLink,
    MaterialCost,
    LightweightTarget,
)
from datetime import datetime


suppliers_data = [
    {"name": "宝钢股份", "country": "中国", "material_category": "高强度钢,传统钢材", "contact_info": "021-88888888", "description": "中国最大钢铁企业"},
    {"name": "鞍钢集团", "country": "中国", "material_category": "高强度钢,传统钢材,热冲压钢", "contact_info": "0412-66666666", "description": "大型钢铁联合企业"},
    {"name": "中国铝业", "country": "中国", "material_category": "铝合金,压铸铝合金", "contact_info": "010-88888888", "description": "中国铝工业龙头"},
    {"name": "忠旺集团", "country": "中国", "material_category": "铝合金,工业铝型材", "contact_info": "0419-55555555", "description": "全球第二大工业铝挤压产品制造商"},
    {"name": "云海金属", "country": "中国", "material_category": "镁合金", "contact_info": "025-77777777", "description": "镁合金行业领先企业"},
    {"name": "中复神鹰", "country": "中国", "material_category": "碳纤维复合材料", "contact_info": "0518-44444444", "description": "碳纤维国产化先锋"},
    {"name": "光威复材", "country": "中国", "material_category": "碳纤维复合材料,玻纤增强复合材料", "contact_info": "0631-33333333", "description": "碳纤维及复合材料全产业链企业"},
    {"name": "中国巨石", "country": "中国", "material_category": "玻纤增强复合材料", "contact_info": "0573-22222222", "description": "全球玻璃纤维行业龙头"},
    {"name": "金发科技", "country": "中国", "material_category": "工程塑料,玻纤增强聚丙烯", "contact_info": "020-11111111", "description": "改性塑料行业龙头"},
    {"name": "巴斯夫中国", "country": "德国", "material_category": "工程塑料", "contact_info": "021-99999999", "description": "全球领先化工企业"},
    {"name": "杜邦中国", "country": "美国", "material_category": "工程塑料,高性能材料", "contact_info": "021-88888888", "description": "全球创新材料领导者"},
    {"name": "宝钛股份", "country": "中国", "material_category": "钛合金", "contact_info": "0917-66666666", "description": "中国钛工业领军企业"},
    {"name": "诺贝丽斯", "country": "美国", "material_category": "铝合金,汽车铝板", "contact_info": "021-77777777", "description": "全球铝轧制品巨头"},
    {"name": "蒂森克虏伯", "country": "德国", "material_category": "高强度钢,热冲压钢", "contact_info": "021-66666666", "description": "德国钢铁巨头"},
    {"name": "安赛乐米塔尔", "country": "卢森堡", "material_category": "高强度钢,先进高强度钢", "contact_info": "021-55555555", "description": "全球最大钢铁生产商"},
]

manufacturers_data = [
    {"name": "比亚迪", "country": "中国", "description": "新能源汽车领导者"},
    {"name": "特斯拉", "country": "美国", "description": "纯电动汽车先驱"},
    {"name": "丰田", "country": "日本", "description": "全球最大汽车制造商"},
    {"name": "大众", "country": "德国", "description": "欧洲最大汽车集团"},
    {"name": "吉利", "country": "中国", "description": "中国自主品牌代表"},
    {"name": "宝马", "country": "德国", "description": "豪华汽车品牌"},
    {"name": "奔驰", "country": "德国", "description": "高端汽车制造商"},
    {"name": "长城", "country": "中国", "description": "SUV和新能源汽车制造商"},
    {"name": "广汽", "country": "中国", "description": "大型汽车集团"},
    {"name": "蔚来", "country": "中国", "description": "高端智能电动车品牌"},
]

body_parts_data = [
    {"name": "前保险杠", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 12.5},
    {"name": "后保险杠", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 10.8},
    {"name": "发动机罩", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 18.2},
    {"name": "行李厢盖", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 15.6},
    {"name": "前翼子板", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 4.5},
    {"name": "后翼子板", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 5.2},
    {"name": "车门", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 25.0},
    {"name": "车顶", "category": "覆盖件", "default_traditional_material": "传统钢材", "typical_weight": 22.0},
    {"name": "前纵梁", "category": "结构件", "default_traditional_material": "传统钢材", "typical_weight": 15.0},
    {"name": "后纵梁", "category": "结构件", "default_traditional_material": "传统钢材", "typical_weight": 12.0},
    {"name": "A柱", "category": "结构件", "default_traditional_material": "传统钢材", "typical_weight": 8.5},
    {"name": "B柱", "category": "结构件", "default_traditional_material": "传统钢材", "typical_weight": 9.2},
    {"name": "门槛梁", "category": "结构件", "default_traditional_material": "传统钢材", "typical_weight": 11.0},
    {"name": "座椅骨架", "category": "内饰件", "default_traditional_material": "传统钢材", "typical_weight": 18.0},
    {"name": "仪表板骨架", "category": "内饰件", "default_traditional_material": "传统钢材", "typical_weight": 12.5},
    {"name": "副车架", "category": "底盘件", "default_traditional_material": "传统钢材", "typical_weight": 25.0},
    {"name": "控制臂", "category": "底盘件", "default_traditional_material": "传统钢材", "typical_weight": 6.5},
    {"name": "转向节", "category": "底盘件", "default_traditional_material": "传统钢材", "typical_weight": 4.8},
    {"name": "电池包壳体", "category": "新能源部件", "default_traditional_material": "传统钢材", "typical_weight": 35.0},
    {"name": "电机壳体", "category": "新能源部件", "default_traditional_material": "传统钢材", "typical_weight": 28.0},
]

materials_data = [
    {"name": "传统低碳钢", "category": MaterialCategory.TRADITIONAL_STEEL, "is_lightweight": False,
     "density": 7.85, "typical_price_per_kg": 6.5, "tensile_strength": 350},
    {"name": "高强度钢DP600", "category": MaterialCategory.HIGH_STRENGTH_STEEL, "is_lightweight": True,
     "density": 7.85, "typical_price_per_kg": 9.5, "tensile_strength": 600},
    {"name": "先进高强度钢DP980", "category": MaterialCategory.HIGH_STRENGTH_STEEL, "is_lightweight": True,
     "density": 7.85, "typical_price_per_kg": 12.0, "tensile_strength": 980},
    {"name": "热冲压钢22MnB5", "category": MaterialCategory.HIGH_STRENGTH_STEEL, "is_lightweight": True,
     "density": 7.85, "typical_price_per_kg": 14.5, "tensile_strength": 1500},
    {"name": "6061铝合金", "category": MaterialCategory.ALUMINUM_ALLOY, "is_lightweight": True,
     "density": 2.7, "typical_price_per_kg": 28.0, "tensile_strength": 310},
    {"name": "7075铝合金", "category": MaterialCategory.ALUMINUM_ALLOY, "is_lightweight": True,
     "density": 2.81, "typical_price_per_kg": 45.0, "tensile_strength": 572},
    {"name": "压铸铝合金", "category": MaterialCategory.ALUMINUM_ALLOY, "is_lightweight": True,
     "density": 2.75, "typical_price_per_kg": 25.0, "tensile_strength": 240},
    {"name": "AZ31镁合金", "category": MaterialCategory.MAGNESIUM_ALLOY, "is_lightweight": True,
     "density": 1.78, "typical_price_per_kg": 65.0, "tensile_strength": 255},
    {"name": "碳纤维增强复合材料CFRP", "category": MaterialCategory.CARBON_FIBER, "is_lightweight": True,
     "density": 1.55, "typical_price_per_kg": 120.0, "tensile_strength": 700},
    {"name": "玻纤增强复合材料GFRP", "category": MaterialCategory.GLASS_FIBER, "is_lightweight": True,
     "density": 1.95, "typical_price_per_kg": 35.0, "tensile_strength": 450},
    {"name": "玻纤增强聚丙烯", "category": MaterialCategory.GLASS_FIBER, "is_lightweight": True,
     "density": 1.12, "typical_price_per_kg": 18.0, "tensile_strength": 90},
    {"name": "尼龙66+30%GF", "category": MaterialCategory.ENGINEERING_PLASTIC, "is_lightweight": True,
     "density": 1.38, "typical_price_per_kg": 22.0, "tensile_strength": 180},
    {"name": "PBT+30%GF", "category": MaterialCategory.ENGINEERING_PLASTIC, "is_lightweight": True,
     "density": 1.5, "typical_price_per_kg": 20.0, "tensile_strength": 130},
    {"name": "PC/ABS合金", "category": MaterialCategory.ENGINEERING_PLASTIC, "is_lightweight": True,
     "density": 1.15, "typical_price_per_kg": 25.0, "tensile_strength": 65},
    {"name": "TC4钛合金", "category": MaterialCategory.TITANIUM_ALLOY, "is_lightweight": True,
     "density": 4.43, "typical_price_per_kg": 180.0, "tensile_strength": 900},
]

vehicle_types = ["轿车", "SUV", "MPV", "皮卡", "跑车", "微型车"]

model_names_by_manufacturer = {
    "比亚迪": ["汉EV", "唐DM", "宋PLUS", "海豚", "海豹", "元PLUS", "秦PLUS", "护卫舰07", "仰望U8", "腾势D9"],
    "特斯拉": ["Model 3", "Model Y", "Model S", "Model X", "Cybertruck", "Roadster"],
    "丰田": ["凯美瑞", "汉兰达", "卡罗拉", "RAV4荣放", "赛那", "亚洲龙", "皇冠陆放", "凌放"],
    "大众": ["帕萨特", "迈腾", "途观L", "速腾", "高尔夫", "探岳", "途昂", "ID.4", "ID.6"],
    "吉利": ["星越L", "帝豪", "博越", "星瑞", "缤越", "嘉际", "极氪001", "极氪007", "银河L7"],
    "宝马": ["3系", "5系", "7系", "X3", "X5", "i3", "iX3", "X7", "M4"],
    "奔驰": ["C级", "E级", "S级", "GLC", "GLE", "GLS", "EQE", "EQS", "AMG GT"],
    "长城": ["哈弗H6", "哈弗大狗", "坦克300", "坦克500", "欧拉好猫", "魏牌蓝山", "长城炮"],
    "广汽": ["传祺GS8", "传祺M8", "广汽埃安S", "广汽埃安Y", "影豹", "影酷", "昊铂GT"],
    "蔚来": ["ES6", "ES8", "ET5", "ET7", "EC6", "EC7", "ES7", "ET9"],
}

base_weights_by_type = {
    "轿车": [1350, 1450, 1550, 1650, 1750, 1850],
    "SUV": [1650, 1750, 1850, 1950, 2050, 2150, 2250],
    "MPV": [1850, 1950, 2050, 2150, 2250],
    "皮卡": [1950, 2050, 2150, 2250],
    "跑车": [1450, 1550, 1650, 1750],
    "微型车": [950, 1050, 1150, 1250],
}

lightweight_parts = {
    "覆盖件": [
        {"material": "6061铝合金", "reduction_ratio": 0.40},
        {"material": "先进高强度钢DP980", "reduction_ratio": 0.20},
        {"material": "玻纤增强聚丙烯", "reduction_ratio": 0.35},
        {"material": "碳纤维增强复合材料CFRP", "reduction_ratio": 0.60},
    ],
    "结构件": [
        {"material": "热冲压钢22MnB5", "reduction_ratio": 0.25},
        {"material": "先进高强度钢DP980", "reduction_ratio": 0.18},
        {"material": "7075铝合金", "reduction_ratio": 0.45},
    ],
    "内饰件": [
        {"material": "玻纤增强聚丙烯", "reduction_ratio": 0.40},
        {"material": "尼龙66+30%GF", "reduction_ratio": 0.35},
        {"material": "PC/ABS合金", "reduction_ratio": 0.45},
        {"material": "AZ31镁合金", "reduction_ratio": 0.55},
    ],
    "底盘件": [
        {"material": "6061铝合金", "reduction_ratio": 0.40},
        {"material": "压铸铝合金", "reduction_ratio": 0.38},
        {"material": "7075铝合金", "reduction_ratio": 0.42},
    ],
    "新能源部件": [
        {"material": "6061铝合金", "reduction_ratio": 0.40},
        {"material": "碳纤维增强复合材料CFRP", "reduction_ratio": 0.55},
        {"material": "玻纤增强复合材料GFRP", "reduction_ratio": 0.38},
    ],
}

targets_data = [
    {"manufacturer_name": "比亚迪", "target_year": 2026, "target_type": "整车减重率", "target_value": 10.0, "unit": "%", "description": "2026年整车平均减重率达到10%"},
    {"manufacturer_name": "比亚迪", "target_year": 2027, "target_type": "整车减重率", "target_value": 12.5, "unit": "%", "description": "2027年整车平均减重率达到12.5%"},
    {"manufacturer_name": "比亚迪", "target_year": 2028, "target_type": "整车减重率", "target_value": 15.0, "unit": "%", "description": "2028年整车平均减重率达到15%"},
    {"manufacturer_name": "特斯拉", "target_year": 2026, "target_type": "整车减重率", "target_value": 11.0, "unit": "%", "description": "2026年整车平均减重率达到11%"},
    {"manufacturer_name": "特斯拉", "target_year": 2027, "target_type": "整车减重率", "target_value": 13.5, "unit": "%", "description": "2027年整车平均减重率达到13.5%"},
    {"manufacturer_name": "特斯拉", "target_year": 2026, "target_type": "轻量化应用率", "target_value": 60.0, "unit": "%", "description": "2026年轻量化材料应用率达到60%"},
    {"manufacturer_name": "丰田", "target_year": 2026, "target_type": "整车减重率", "target_value": 9.0, "unit": "%", "description": "2026年整车平均减重率达到9%"},
    {"manufacturer_name": "丰田", "target_year": 2027, "target_type": "整车减重率", "target_value": 11.5, "unit": "%", "description": "2027年整车平均减重率达到11.5%"},
    {"manufacturer_name": "大众", "target_year": 2026, "target_type": "整车减重率", "target_value": 9.5, "unit": "%", "description": "2026年整车平均减重率达到9.5%"},
    {"manufacturer_name": "大众", "target_year": 2027, "target_type": "整车减重率", "target_value": 12.0, "unit": "%", "description": "2027年整车平均减重率达到12%"},
    {"manufacturer_name": "吉利", "target_year": 2026, "target_type": "整车减重率", "target_value": 8.5, "unit": "%", "description": "2026年整车平均减重率达到8.5%"},
    {"manufacturer_name": "吉利", "target_year": 2027, "target_type": "整车减重率", "target_value": 11.0, "unit": "%", "description": "2027年整车平均减重率达到11%"},
    {"manufacturer_name": "宝马", "target_year": 2026, "target_type": "整车减重率", "target_value": 10.5, "unit": "%", "description": "2026年整车平均减重率达到10.5%"},
    {"manufacturer_name": "奔驰", "target_year": 2026, "target_type": "整车减重率", "target_value": 10.0, "unit": "%", "description": "2026年整车平均减重率达到10%"},
    {"manufacturer_name": "长城", "target_year": 2026, "target_type": "整车减重率", "target_value": 8.0, "unit": "%", "description": "2026年整车平均减重率达到8%"},
    {"manufacturer_name": "广汽", "target_year": 2026, "target_type": "整车减重率", "target_value": 8.5, "unit": "%", "description": "2026年整车平均减重率达到8.5%"},
    {"manufacturer_name": "蔚来", "target_year": 2026, "target_type": "整车减重率", "target_value": 11.5, "unit": "%", "description": "2026年整车平均减重率达到11.5%"},
    {"manufacturer_name": "蔚来", "target_year": 2026, "target_type": "轻量化应用率", "target_value": 65.0, "unit": "%", "description": "2026年轻量化材料应用率达到65%"},
]

material_supplier_mapping = {
    "传统低碳钢": [("宝钢股份", 6.2, True), ("鞍钢集团", 6.0, False)],
    "高强度钢DP600": [("宝钢股份", 9.2, True), ("蒂森克虏伯", 10.5, False)],
    "先进高强度钢DP980": [("宝钢股份", 11.8, True), ("安赛乐米塔尔", 12.8, False)],
    "热冲压钢22MnB5": [("鞍钢集团", 14.2, True), ("蒂森克虏伯", 15.5, False)],
    "6061铝合金": [("中国铝业", 27.5, True), ("忠旺集团", 27.0, True), ("诺贝丽斯", 29.0, False)],
    "7075铝合金": [("忠旺集团", 44.5, True), ("中国铝业", 45.0, False)],
    "压铸铝合金": [("中国铝业", 24.5, True), ("诺贝丽斯", 25.8, False)],
    "AZ31镁合金": [("云海金属", 64.0, True)],
    "碳纤维增强复合材料CFRP": [("光威复材", 118.0, True), ("中复神鹰", 115.0, True)],
    "玻纤增强复合材料GFRP": [("中国巨石", 34.5, True), ("光威复材", 35.0, False)],
    "玻纤增强聚丙烯": [("金发科技", 17.8, True), ("中国巨石", 18.2, False)],
    "尼龙66+30%GF": [("巴斯夫中国", 21.5, True), ("金发科技", 22.0, True), ("杜邦中国", 23.0, False)],
    "PBT+30%GF": [("巴斯夫中国", 19.8, True), ("金发科技", 20.2, False)],
    "PC/ABS合金": [("巴斯夫中国", 24.5, True), ("杜邦中国", 25.5, False)],
    "TC4钛合金": [("宝钛股份", 178.0, True)],
}


def init_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(Manufacturer).count() == 0:
            print("正在初始化车企数据...")
            for mfg_data in manufacturers_data:
                mfg = Manufacturer(**mfg_data)
                db.add(mfg)
            db.commit()

        if db.query(BodyPart).count() == 0:
            print("正在初始化车身部位数据...")
            for part_data in body_parts_data:
                part = BodyPart(**part_data)
                db.add(part)
            db.commit()

        if db.query(Material).count() == 0:
            print("正在初始化材料数据...")
            for mat_data in materials_data:
                mat = Material(**mat_data)
                db.add(mat)
            db.commit()

        if db.query(VehicleModel).count() == 0:
            print("正在初始化车型和材料应用数据...")
            manufacturers = db.query(Manufacturer).all()
            mfg_map = {m.name: m for m in manufacturers}

            materials = db.query(Material).all()
            mat_map = {m.name: m for m in materials}

            body_parts = db.query(BodyPart).all()

            for mfg_name, model_names in model_names_by_manufacturer.items():
                mfg = mfg_map[mfg_name]

                for i, model_name in enumerate(model_names):
                    v_type = random.choice(vehicle_types)
                    year = 2019 + (i % 6)
                    base_weight = random.choice(base_weights_by_type[v_type])

                    vehicle = VehicleModel(
                        name=model_name,
                        manufacturer_id=mfg.id,
                        vehicle_type=v_type,
                        year=year,
                        base_weight=base_weight,
                        target_weight=base_weight * (0.92 - random.random() * 0.1),
                        description=f"{mfg_name} {model_name} {year}款 {v_type}"
                    )
                    db.add(vehicle)
                    db.flush()

                    random.shuffle(body_parts)
                    num_lightweight = random.randint(6, 15)

                    for j, part in enumerate(body_parts):
                        is_lightweight = j < num_lightweight

                        if is_lightweight:
                            category_parts = lightweight_parts.get(part.category, lightweight_parts["覆盖件"])
                            lw_option = random.choice(category_parts)
                            mat = mat_map[lw_option["material"]]
                            traditional_mat = mat_map["传统低碳钢"]

                            traditional_usage = part.typical_weight * (0.8 + random.random() * 0.4)
                            reduction = traditional_usage * lw_option["reduction_ratio"]
                            actual_usage = traditional_usage - reduction

                            if j < num_lightweight * 0.6:
                                status = ApplicationStatus.MASS_PRODUCTION
                            elif j < num_lightweight * 0.85:
                                status = ApplicationStatus.TRIAL
                            else:
                                status = ApplicationStatus.PLANNING

                        else:
                            mat = mat_map["传统低碳钢"]
                            traditional_mat = None
                            traditional_usage = None
                            reduction = 0
                            actual_usage = part.typical_weight * (0.8 + random.random() * 0.4)
                            status = ApplicationStatus.MASS_PRODUCTION

                        total_usage = sum(
                            p.typical_weight * 0.9 for p in body_parts
                        )
                        weight_ratio = (actual_usage / total_usage) * 100

                        app = MaterialApplication(
                            vehicle_model_id=vehicle.id,
                            body_part_id=part.id,
                            material_id=mat.id,
                            material_usage_kg=round(actual_usage, 2),
                            weight_ratio=round(weight_ratio, 2),
                            status=status,
                            traditional_material_id=traditional_mat.id if traditional_mat else None,
                            traditional_usage_kg=round(traditional_usage, 2) if traditional_usage else None,
                            weight_reduction_kg=round(reduction, 2),
                            application_year=year if status == ApplicationStatus.MASS_PRODUCTION else (
                                year + 1 if status == ApplicationStatus.TRIAL else year + 2
                            ),
                            notes=f"{part.name}采用{mat.name}" if is_lightweight else f"{part.name}采用传统钢材"
                        )
                        db.add(app)

                    print(f"  已创建车型: {mfg_name} {model_name}")

            db.commit()

        if db.query(Supplier).count() == 0:
            print("正在初始化供应商数据...")
            for sup_data in suppliers_data:
                sup = Supplier(**sup_data)
                db.add(sup)
            db.commit()

        if db.query(MaterialSupplierLink).count() == 0:
            print("正在初始化材料-供应商关联数据...")
            suppliers = db.query(Supplier).all()
            sup_map = {s.name: s for s in suppliers}
            materials = db.query(Material).all()
            mat_map = {m.name: m for m in materials}

            for mat_name, supplier_list in material_supplier_mapping.items():
                mat = mat_map.get(mat_name)
                if not mat:
                    continue
                for sup_name, price, is_preferred in supplier_list:
                    sup = sup_map.get(sup_name)
                    if not sup:
                        continue
                    link = MaterialSupplierLink(
                        material_id=mat.id,
                        supplier_id=sup.id,
                        supply_price_per_kg=price,
                        supply_region="华东",
                        quality_grade="A级",
                        is_preferred=is_preferred
                    )
                    db.add(link)
            db.commit()

        if db.query(MaterialCost).count() == 0:
            print("正在初始化材料成本数据...")
            suppliers = db.query(Supplier).all()
            sup_map = {s.name: s for s in suppliers}
            materials = db.query(Material).all()
            mat_map = {m.name: m for m in materials}
            links = db.query(MaterialSupplierLink).all()

            for link in links:
                cost = MaterialCost(
                    material_id=link.material_id,
                    supplier_id=link.supplier_id,
                    cost_type="采购价",
                    cost_value=link.supply_price_per_kg,
                    unit="CNY/kg",
                    effective_date=datetime(2026, 1, 1),
                    expiry_date=datetime(2026, 12, 31),
                    notes=f"{link.material.name if link.material else ''}采购价格"
                )
                db.add(cost)

            for mat_name, supplier_list in material_supplier_mapping.items():
                mat = mat_map.get(mat_name)
                if not mat:
                    continue
                processing_cost = MaterialCost(
                    material_id=mat.id,
                    cost_type="加工费",
                    cost_value=random.uniform(2, 8),
                    unit="CNY/kg",
                    effective_date=datetime(2026, 1, 1),
                    notes=f"{mat.name}加工费用"
                )
                db.add(processing_cost)
            db.commit()

        if db.query(LightweightTarget).count() == 0:
            print("正在初始化轻量化目标数据...")
            manufacturers = db.query(Manufacturer).all()
            mfg_map = {m.name: m for m in manufacturers}

            for target_data in targets_data:
                mfg = mfg_map.get(target_data["manufacturer_name"])
                if not mfg:
                    continue
                target = LightweightTarget(
                    manufacturer_id=mfg.id,
                    target_year=target_data["target_year"],
                    target_type=target_data["target_type"],
                    target_value=target_data["target_value"],
                    unit=target_data["unit"],
                    description=target_data["description"]
                )
                db.add(target)
            db.commit()

        print("\n数据库初始化完成!")
        print(f"车企数量: {db.query(Manufacturer).count()}")
        print(f"车身部位数量: {db.query(BodyPart).count()}")
        print(f"材料数量: {db.query(Material).count()}")
        print(f"车型数量: {db.query(VehicleModel).count()}")
        print(f"材料应用记录数量: {db.query(MaterialApplication).count()}")
        print(f"供应商数量: {db.query(Supplier).count()}")
        print(f"材料-供应商关联数量: {db.query(MaterialSupplierLink).count()}")
        print(f"材料成本记录数量: {db.query(MaterialCost).count()}")
        print(f"轻量化目标数量: {db.query(LightweightTarget).count()}")

    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
