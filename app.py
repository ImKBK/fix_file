import csv
from io import BytesIO

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Fix Misaligned CSV Rows", layout="centered")

st.header("Fix Misaligned CSV Rows")
st.info("Upload a misaligned **CSV file**.")

csv_file = st.file_uploader("Upload CSV file", type=["csv"], key="csv_fixer")

expected_columns = st.number_input("Expected number of columns", min_value=2, max_value=50, value=7)

if csv_file:
    try:
        content = csv_file.read().decode("utf-8", errors="ignore")
        reader = csv.reader(content.splitlines())
        header = next(reader)

        cleaned_rows = [header]
        dropped = 0

        for row in reader:
            if len(row) > expected_columns:
                fixed_row = [row[0]]
                merge_count = len(row) - expected_columns + 1
                description = ",".join(row[1:1 + merge_count])
                fixed_row.append(description)
                fixed_row += row[1 + merge_count:]
                if len(fixed_row) == expected_columns:
                    cleaned_rows.append(fixed_row)
                else:
                    dropped += 1
            elif len(row) == expected_columns:
                cleaned_rows.append(row)
            else:
                dropped += 1

        df_cleaned = pd.DataFrame(cleaned_rows[1:], columns=cleaned_rows[0])

        output_cleaned = BytesIO()
        df_cleaned.to_excel(output_cleaned, index=False)

        st.success(" File cleaned successfully.")
        st.download_button(
            label="Download Cleaned Excel",
            data=output_cleaned.getvalue(),
            file_name="cleaned_file.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        if dropped > 0:
            st.warning(f"Dropped {dropped} rows that could not be fixed.")

    except Exception as e:
        st.error(f"Error fixing CSV: {e}")
