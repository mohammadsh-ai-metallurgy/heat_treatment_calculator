# src/calculator.py
import pandas as pd
import numpy as np
from data_loader import load_steel_data, load_grossmann_factors
class HeatTreatmentCalculator:
    """
    کلاس محاسبات عملیات حرارتی
    """
    
    def __init__(self):
        """بارگذاری دیتابیس‌ها در زمان ایجاد شیء"""
        self.steel_df = load_steel_data()
        self.grossmann_df = load_grossmann_factors()
    
    def calculate_austenitizing_temperature(self, composition):
        """
        محاسبه دمای آستنیته‌کردن بر اساس ترکیب شیمیایی
        فرمول: Ac3 = 910 - 203√C - 15.2Ni + 44.7Si + 104V + 31.5Mo + 13.1Cr
        (فرمول تجربی از کتاب)
        """
        C = composition.get('C', 0.30)
        Si = composition.get('Si', 0.25)
        Cr = composition.get('Cr', 0)
        Ni = composition.get('Ni', 0)
        Mo = composition.get('Mo', 0)
        V = composition.get('V', 0)
        
        # فرمول تجربی برای دمای آستنیته‌کردن
        Ac3 = 910 - (203 * np.sqrt(C)) - (15.2 * Ni) + (44.7 * Si) + (104 * V) + (31.5 * Mo) + (13.1 * Cr)
        
        # محدود کردن به بازه منطقی
        Ac3 = max(750, min(1050, Ac3))
        
        # دمای آستنیته‌کردن نهایی: 30-50 درجه بالای Ac3
        austenitizing_temp = Ac3 + 40
        
        return round(austenitizing_temp, 0)
    
    def get_grossmann_factor(self, element, carbon_percent):
        """
        دریافت ضریب Grossmann برای یک عنصر خاص بر اساس درصد کربن
        """
        # پیدا کردن نزدیک‌ترین مقدار کربن در دیتابیس
        carbon_col = f'C{carbon_percent:.2f}'.replace('0.', 'C')
        # ساده‌سازی: از یک جدول داخلی استفاده می‌کنیم
        factors = {
            'Mn': {0.20: 1.667, 0.30: 2.000, 0.40: 2.333, 0.50: 2.667, 0.60: 3.000},
            'Si': {0.20: 1.140, 0.30: 1.210, 0.40: 1.280, 0.50: 1.350, 0.60: 1.420},
            'Ni': {0.20: 1.073, 0.30: 1.109, 0.40: 1.146, 0.50: 1.182, 0.60: 1.219},
            'Cr': {0.20: 1.432, 0.30: 1.648, 0.40: 1.864, 0.50: 2.080, 0.60: 2.296},
            'Mo': {0.20: 1.600, 0.30: 1.900, 0.40: 2.200, 0.50: 2.500, 0.60: 2.800}
        }
        
        if element in factors:
            # پیدا کردن نزدیک‌ترین مقدار
            closest_carbon = min(factors[element].keys(), key=lambda x: abs(x - carbon_percent))
            return factors[element][closest_carbon]
        return 1.0
    
    def calculate_hardenability(self, composition):
        """
        محاسبه سختی‌پذیری (DI) با استفاده از ضرایب Grossmann
        DI = Base_Diameter × F_Mn × F_Si × F_Ni × F_Cr × F_Mo
        """
        C = composition.get('C', 0.30)
        Mn = composition.get('Mn', 0.75)
        Si = composition.get('Si', 0.25)
        Ni = composition.get('Ni', 0)
        Cr = composition.get('Cr', 0)
        Mo = composition.get('Mo', 0)
        
        # قطر پایه بر اساس درصد کربن
        base_diameter = 0.1 + (0.5 * C)  # تخمین ساده
        
        # دریافت ضرایب
        F_Mn = self.get_grossmann_factor('Mn', Mn)
        F_Si = self.get_grossmann_factor('Si', Si)
        F_Ni = self.get_grossmann_factor('Ni', Ni)
        F_Cr = self.get_grossmann_factor('Cr', Cr)
        F_Mo = self.get_grossmann_factor('Mo', Mo)
        
        # محاسبه DI
        DI = base_diameter * F_Mn * F_Si * F_Ni * F_Cr * F_Mo
        
        return round(DI, 2)
    
    def select_quenchant(self, composition):
        """
        انتخاب محیط کوئنچ بر اساس ترکیب شیمیایی و سختی‌پذیری
        """
        DI = self.calculate_hardenability(composition)
        
        if DI > 5.0:
            return "روغن (Oil) - سختی‌پذیری بالا، خطر ترک کم"
        elif DI > 2.5:
            return "آب (Water) - سختی‌پذیری متوسط، نیاز به احتیاط"
        elif DI > 1.5:
            return "آب نمک (Brine) - سختی‌پذیری کم، خنک‌کنندگی بالا"
        else:
            return "هوا (Air) - سختی‌پذیری بسیار کم"
    
    def calculate_tempering_temperature(self, composition, target_hardness):
        """
        محاسبه دمای تمپر بر اساس سختی هدف
        """
        C = composition.get('C', 0.30)
        
        # فرمول تجربی برای دمای تمپر
        # برای فولادهای کربنی: T(°C) = 500 - (target_HRC - 20) × 10 + (C% × 50)
        tempering_temp = 500 - ((target_hardness - 20) * 10) + (C * 50)
        
        # محدود کردن به بازه منطقی
        tempering_temp = max(150, min(700, tempering_temp))
        
        return round(tempering_temp, 0)
    
    def calculate_holding_time(self, diameter_mm):
        """
        محاسبه زمان نگهداری بر اساس قطر قطعه (دقیقه)
        """
        # زمان نگهداری: 1 دقیقه به ازای هر 1 میلی‌متر قطر
        holding_time = diameter_mm * 1.5
        
        # محدود کردن به بازه منطقی
        holding_time = max(15, min(300, holding_time))
        
        return round(holding_time, 0)

# تست سریع
if __name__ == "__main__":
    print("🧪 تست کلاس محاسبات عملیات حرارتی...")
    
    # یک نمونه ترکیب شیمیایی (AISI 4140)
    test_composition = {
        'C': 0.40,
        'Mn': 0.85,
        'Si': 0.25,
        'Cr': 1.00,
        'Ni': 0,
        'Mo': 0.20,
        'V': 0
    }
    
    calc = HeatTreatmentCalculator()
    
    print(f"\n📊 ترکیب شیمیایی تست: AISI 4140")
    print(f"   C: {test_composition['C']}%, Mn: {test_composition['Mn']}%, Cr: {test_composition['Cr']}%, Mo: {test_composition['Mo']}%")
    
    aust_temp = calc.calculate_austenitizing_temperature(test_composition)
    print(f"\n🔥 دمای آستنیته‌کردن: {aust_temp}°C")
    
    DI = calc.calculate_hardenability(test_composition)
    print(f"📏 سختی‌پذیری (DI): {DI} اینچ")
    
    quenchant = calc.select_quenchant(test_composition)
    print(f"💧 محیط کوئنچ پیشنهادی: {quenchant}")
    
    target_hardness = 50
    temper_temp = calc.calculate_tempering_temperature(test_composition, target_hardness)
    print(f"🌡️ دمای تمپر برای سختی {target_hardness} HRC: {temper_temp}°C")
    
    diameter = 50
    holding_time = calc.calculate_holding_time(diameter)
    print(f"⏱️ زمان نگهداری برای قطر {diameter} mm: {holding_time} دقیقه")