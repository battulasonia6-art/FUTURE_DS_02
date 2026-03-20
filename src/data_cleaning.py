import pandas as pd

def load_data(path):
    df = pd.read_csv(path)
    print("Data Loaded Successfully")
    print(df.head())
    return df

def clean_data(df):
    print("\nChecking Missing Values:\n", df.isnull().sum())

    # Fill missing numerical values
    num_cols = df.select_dtypes(include=['int64','float64']).columns
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    # Fill missing categorical values
    cat_cols = df.select_dtypes(include=['object']).columns
    df[cat_cols] = df[cat_cols].fillna("Unknown")

    print("\nMissing Values After Cleaning:\n", df.isnull().sum())
    return df

def save_cleaned_data(df, path):
    df.to_csv(path, index=False)
    print(f"\nCleaned data saved at {path}")

if __name__ == "__main__":
    df = load_data("data/customers.csv")
    df = clean_data(df)
    save_cleaned_data(df, "outputs/cleaned_data.csv")