# app.py - برنامه اصلی با منوی تعاملی
import sys
import os

# افزودن مسیر src به مسیرهای جستجوی پایتون
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_steel_data, get_steel_list
from calculator import HeatTreatmentCalculator

def display_header():
    """نمایش هدر برنامه"""
    print("\n" + "="*70)
    print("🔥 ماشین‌حساب پارامترهای عملیات حرارتی فولادها")
    print("   (Heat Treatment Parameters Calculator)")
    print("="*70)

def get_user_input_manual():
    """گرفتن ورودی دستی از کاربر"""
    print("\n📥 لطفاً اطلاعات زیر را وارد کنید:\n")
    
    print("【 ترکیب شیمیایی (درصد) 】")
    C = float(input("   کربن (C) درصد: "))
    Mn = float(input("   منگنز (Mn) درصد: "))
    Si = float(input("   سیلیسیم (Si) درصد: "))
    Cr = float(input("   کروم (Cr) درصد: "))
    Ni = float(input("   نیکل (Ni) درصد: "))
    Mo = float(input("   مولیبدن (Mo) درصد: "))
    V = float(input("   وانادیم (V) درصد: "))
    
    print("\n【 ابعاد قطعه 】")
    diameter = float(input("   قطر معادل قطعه (mm): "))
    
    print("\n【 خواص هدف 】")
    target_hardness = float(input("   سختی هدف (HRC): "))
    
    return {
        'C': C, 'Mn': Mn, 'Si': Si, 'Cr': Cr, 'Ni': Ni, 'Mo': Mo, 'V': V,
        'diameter': diameter,
        'target_hardness': target_hardness
    }

def display_results(result):
    """نمایش نتایج محاسبات"""
    print("\n" + "="*70)
    print("📊 نتایج محاسبات عملیات حرارتی:")
    print("="*70)
    
    print(f"\n🔥 دمای آستنیته‌کردن: {result['austenitizing_temp']} °C")
    print(f"⏱️ زمان نگهداری: {result['holding_time']} دقیقه")
    print(f"📏 سختی‌پذیری (DI): {result['DI']} اینچ")
    print(f"💧 محیط کوئنچ پیشنهادی: {result['quenchant']}")
    print(f"🌡️ دمای تمپر: {result['tempering_temp']} °C")
    print(f"🔨 سختی پیش‌بینی‌شده: {result['predicted_hardness']} HRC")
    
    print("\n" + "-"*70)
    print("📌 توصیه‌ها و هشدارها:")
    print("-"*70)
    
    for recommendation in result['recommendations']:
        print(f"   • {recommendation}")
    
    print("="*70)

def main():
    """برنامه اصلی"""
    
    display_header()
    
    # بارگذاری دیتابیس
    try:
        steel_df = load_steel_data()
        print(f"✅ دیتابیس با {len(steel_df)} فولاد بارگذاری شد!")
    except Exception as e:
        print(f"❌ خطا در بارگذاری دیتابیس: {e}")
        return
    
    # ایجاد شیء محاسبه‌گر
    calculator = HeatTreatmentCalculator()
    
    while True:
        print("\n" + "-"*70)
        print("📋 منوی اصلی:")
        print("  1. 🔧 محاسبه با ورودی دستی")
        print("  2. 📋 مشاهده دیتابیس فولادها")
        print("  3. 🚪 خروج")
        print("-"*70)
        
        choice = input("👉 انتخاب شما (1-3): ")
        
        if choice == '1':
            # دریافت ورودی
            inputs = get_user_input_manual()
            
            # انجام محاسبات
            print("\n🔄 در حال انجام محاسبات...")
            
            try:
                # محاسبه دمای آستنیته‌کردن
                aust_temp = calculator.calculate_austenitizing_temperature(inputs)
                
                # محاسبه زمان نگهداری
                holding_time = calculator.calculate_holding_time(inputs['diameter'])
                
                # محاسبه سختی‌پذیری
                DI = calculator.calculate_hardenability(inputs)
                
                # انتخاب محیط کوئنچ
                quenchant = calculator.select_quenchant(inputs)
                
                # محاسبه دمای تمپر
                temper_temp = calculator.calculate_tempering_temperature(inputs, inputs['target_hardness'])
                
                # پیش‌بینی سختی نهایی (تخمین)
                predicted_hardness = inputs['target_hardness'] * (0.9 + (DI / 10) * 0.1)
                predicted_hardness = min(65, max(20, round(predicted_hardness, 1)))
                
                # تولید توصیه‌ها
                recommendations = []
                if DI < 1.5:
                    recommendations.append("⚠️ سختی‌پذیری پایین است. از کوئنچ سریع (آب نمک) استفاده کنید.")
                elif DI < 3.0:
                    recommendations.append("ℹ️ سختی‌پذیری متوسط است. از کوئنچ با آب یا روغن استفاده کنید.")
                else:
                    recommendations.append("✅ سختی‌پذیری بالا است. از روغن یا هوا برای کوئنچ استفاده کنید.")
                
                if inputs['diameter'] > 100:
                    recommendations.append("⚠️ قطر قطعه بزرگ است. زمان نگهداری را افزایش دهید.")
                
                if inputs['target_hardness'] > 55:
                    recommendations.append("⚠️ سختی هدف بالا است. ریسک ترک در حین کوئنچ وجود دارد.")
                
                # ساخت نتیجه
                result = {
                    'austenitizing_temp': aust_temp,
                    'holding_time': holding_time,
                    'DI': DI,
                    'quenchant': quenchant,
                    'tempering_temp': temper_temp,
                    'predicted_hardness': predicted_hardness,
                    'recommendations': recommendations
                }
                
                display_results(result)
                
            except Exception as e:
                print(f"❌ خطا در محاسبات: {e}")
            
        elif choice == '2':
            print("\n📋 لیست فولادهای موجود:")
            print(steel_df[['نام_فولاد', 'استاندارد', 'C', 'Cr', 'Ni', 'Mo']].to_string(index=False))
            
        elif choice == '3':
            print("\n👋 خداحافظ! موفق باشید.")
            print("📌 پروژه شما در گیت‌هاب: heat-treatment-calculator")
            break
        else:
            print("❌ انتخاب نامعتبر!")

if __name__ == "__main__":
    main()