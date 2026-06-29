import os
import json
import re
from pathlib import Path

# --- CONFIGURATION ---
DATASET_ROOT = Path("./ie_survey_datasets")
OUTPUT_FILE = Path("master_research_data_v2.json")


def clean_xml(text):
    """Removes XML tags to get raw readable text."""
    return re.sub(r'<[^>]+>', '', text).strip()


def parse_brat_ann(ann_path):
    """Parses Brat Standoff format (.ann) files."""
    entities = []
    if ann_path.exists():
        with open(ann_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if line.startswith('T'):  # T1 Task 15 25 Machine Learning
                    parts = line.strip().split('\t')
                    if len(parts) >= 3:
                        label_info = parts[1].split()
                        entities.append({
                            "id": parts[0],
                            "label": label_info[0],
                            "text": parts[2]
                        })
    return entities


def parse_conll_or_tab(content):
    """Parses CoNLL or Tabular data (Word \t Label). Used in ParsCit/Arctic."""
    rows = []
    for line in content.split('\n'):
        parts = line.split()
        if len(parts) >= 2:
            rows.append({"token": parts[0], "label": parts[-1]})
    return rows


def parse_sonal_gupta(content):
    """Regex to catch every tagged item in the Stanford FTD file."""
    mappings = {
        "Research Problem": re.findall(r'name="DOMAIN".*?>(.*?)<', content),
        "Method": re.findall(r'name="FOCUS".*?>(.*?)<', content),
        "Software Tool": re.findall(r'name="TECHNIQUE".*?>(.*?)<', content)
    }
    return {k: v for k, v in mappings.items() if v}


def main():
    master_list = []
    print(f"🔍 Starting Deep Extraction in {DATASET_ROOT}...")

    # Recursively find EVERY file
    all_files = [f for f in DATASET_ROOT.rglob("*") if f.is_file()]

    for file in all_files:
        if "LICENSE" in file.name or ".git" in str(file) or file.suffix == ".py":
            continue

        print(f"  📄 Extracting: {file.relative_to(DATASET_ROOT)}")

        try:
            with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()

            # Base entry metadata
            entry = {
                "paper_id": file.stem,
                "folder_source": file.parent.name,
                "file_name": file.name,
                "file_extension": file.suffix,
                "orkg_data": {}
            }

            # --- Logic by File Type ---

            # 1. ScienceIE pairing (.txt + .ann)
            if file.suffix == ".txt" and (file.parent / (file.stem + ".ann")).exists():
                entry["content"] = content
                entry["orkg_data"]["annotations"] = parse_brat_ann(
                    file.parent / (file.stem + ".ann"))

            # 2. Sonal Gupta Tagged File
            elif "sonal_gupta" in str(file):
                entry["orkg_data"] = parse_sonal_gupta(content)
                entry["content"] = clean_xml(content)

            # 3. XML files (ACL-RD-TEC / Arctic)
            elif file.suffix == ".xml":
                # Keep a snippet of structure
                entry["orkg_data"]["structured_xml"] = content[:500]
                entry["content"] = clean_xml(content)

            # 4. Tabular/CoNLL files (ParsCit / Arctic)
            elif any(x in content[:50] for x in ['\t', '  ']):
                entry["orkg_data"]["tabular_labels"] = parse_conll_or_tab(
                    content)
                entry["content"] = " ".join(
                    [x['token'] for x in entry["orkg_data"]["tabular_labels"][:100]])

            # 5. Fallback for all other files
            else:
                entry["content"] = content[:2000]  # General raw text

            master_list.append(entry)

        except Exception as e:
            print(f"    ⚠️ Error reading {file.name}: {e}")

    # Write the high-resolution JSON
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(master_list, f, indent=4)

    print(f"\n✅ Deep Extraction Complete!")
    print(f"Total entries in {OUTPUT_FILE}: {len(master_list)}")


if __name__ == "__main__":
    main()
