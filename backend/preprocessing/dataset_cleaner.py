import pandas as pd

def dataset_cleaner(df):
    print("Dataset cleaning started...", flush=True)
    df["new_review"] = ( df["subject"].fillna("") + " " + df["message"].fillna("") )
    df["result"] = df["result"].str.lower().str.strip()
    df["result"].isin(["spam","ham"])
    df["result"] = df["result"].map({"ham": 0 , "spam":1})
    df = df.dropna(subset=["result", "new_review"])
    df = df.drop_duplicates(subset=["new_review"], keep=False)
    df = df[df["new_review"].str.strip() != ""]
    print("Dataset cleaning completed", flush=True)
    return df