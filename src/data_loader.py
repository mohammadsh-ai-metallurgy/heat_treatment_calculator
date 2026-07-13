# src/data_loader.py
import pandas as pd
import os

def load_steel_data():
    """
    بارگذاری دیتابیس فولادها
    خروجی: DataFrame شامل مشخصات فولادها
    """
    file_path = os.path.join('data', 'steel_data.csv')
    df = pd.read_csv(file_path)
    return df

def load_grossmann_factors():
    """
    بارگذاری دیتابیس ضرایب Grossmann
    خروجی: DataFrame شامل ضرایب برای عناصر مختلف
    """
    file_path = os.path.join('data', 'grossmann_factors.csv')
    df = pd.read_csv(file_path)
    return df

def get_steel_list():
    """
    دریافت لیست اسامی فولادها
    خروجی: لیستی از نام‌های فولادها
    """
    df = load_steel_data()
    return df['نام_فولاد'].tolist()

def get_grossmann_factor(df, element, carbon_percent):
    """
    دریافت ضریب Grossmann برای یک عنصر خاص بر اساس درصد کربن
    """
    # پیدا کردن نزدیک‌ترین مقدار کربن در دیتابیس
    carbon_values = df['C' + str(element)].values
    # این تابع بعداً کامل می‌شود
    return 1.0

# تست سریع
if __name__ == "__main__":
    print("🧪 تست بارگذاری دیتابیس‌ها...")
    
    steel_df = load_steel_data()
    print(f"✅ دیتابیس فولادها: {len(steel_df)} رکورد")
    print(steel_df[['نام_فولاد', 'استاندارد', 'C', 'Cr', 'Ni', 'Mo']].head())
    
    grossmann_df = load_grossmann_factors()
    print(f"\n✅ دیتابیس ضرایب Grossmann: {len(grossmann_df)} رکورد")
    print(grossmann_df.head())