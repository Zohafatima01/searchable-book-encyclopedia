import pandas as pd
import os

def create_filtered_dataset():
    """
    Reads the full 'names.csv' file and creates a smaller 'filtered_names.csv'
    containing only Fantasy, Horror, and Science Fiction genres.
    This fulfills the scenario suggestion to 'create a filtered copy of the data prior to loading'.
    """
    input_file = 'names.csv'
    output_file = 'filtered_names.csv'
    
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    print("Loading large dataset... this may take a moment.")
    try:
        # Load the dataframe
        df = pd.read_csv(input_file, low_memory=False)
        
        # Filter for comic books
        mask_comic = df['Genre'].str.lower().str.contains('comic|graphic novel', na=False)
        df_comic = df[mask_comic]
        
        # Filter for specific genres
        mask_genres = df_comic['Genre'].str.lower().str.contains('fantasy|horror|science fiction', na=False)
        df_filtered = df_comic[mask_genres].copy()
        
        # Save to new CSV
        df_filtered.to_csv(output_file, index=False)
        print(f"Success! Filtered dataset saved to {output_file}.")
        print(f"Original records: {len(df)}")
        print(f"Filtered records: {len(df_filtered)}")
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    create_filtered_dataset()
