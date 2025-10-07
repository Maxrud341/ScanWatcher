import os
import pandas as pd


def load_contents():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(base_dir)
    excel_path = os.path.join(root_dir, "resourses", "Obsah_Inhalt_1891-1941.xls")

    if not os.path.exists(excel_path):
        raise FileNotFoundError(f"Excel file not found: {excel_path}")


    df = pd.read_excel(excel_path)


    contents = {}

    for _, row in df.iterrows():
        year = int(row.iloc[0]) if not pd.isna(row.iloc[0]) else None
        page = int(row.iloc[1]) if not pd.isna(row.iloc[1]) else None
        title = str(row.iloc[2]) if not pd.isna(row.iloc[2]) else None

        if year is None or page is None or not title:
            continue
        if year not in contents:
            contents[year] = []

        contents[year].append({
            "page": page,
            "title": title.strip()
        })

    return contents


if __name__ == "__main__":
    data = load_contents()
    for year, chapters in data.items():
        print(f"\n{year}:")
        for chapter in chapters:
            print(f"  Page {chapter['page']:>3} → {chapter['title']}")
