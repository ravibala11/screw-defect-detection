#!/usr/bin/env python3
import os
import shutil
import random
import json

def read_classes(base_dir):
    """
    Reads the category/class names from notes.json or classes.txt.
    """
    classes = {}
    
    # 1. Try reading notes.json first (preferred, has explicit IDs)
    notes_path = os.path.join(base_dir, 'notes.json')
    if os.path.exists(notes_path):
        try:
            with open(notes_path, 'r') as f:
                data = json.load(f)
                if 'categories' in data:
                    for cat in data['categories']:
                        classes[int(cat['id'])] = cat['name']
                    print(f"Loaded class names from notes.json: {classes}")
                    return classes
        except Exception as e:
            print(f"Warning: Could not parse notes.json: {e}")

    # 2. Try reading classes.txt (line number indexed)
    classes_path = os.path.join(base_dir, 'classes.txt')
    if os.path.exists(classes_path):
        try:
            with open(classes_path, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
                for idx, name in enumerate(lines):
                    classes[idx] = name
            print(f"Loaded class names from classes.txt: {classes}")
            return classes
        except Exception as e:
            print(f"Warning: Could not parse classes.txt: {e}")

    # 3. Default fallback classes if neither file is readable
    print("Warning: classes metadata not found. Using default fallback classes.")
    return {
        0: 'defect_screw',
        1: 'defect_screw',
        2: 'screw',
        3: 'defect_screw',
        4: 'defect_screw'
    }

def main():
    # Set directories relative to the script's location
    base_dir = os.path.dirname(os.path.abspath(__file__))
    images_dir = os.path.join(base_dir, 'images')
    labels_dir = os.path.join(base_dir, 'labels')

    if not os.path.exists(images_dir) or not os.path.exists(labels_dir):
        print(f"Error: Either 'images' or 'labels' folder does not exist in {base_dir}")
        return

    # Image extensions to support
    img_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.JPG', '.JPEG', '.PNG', '.BMP')

    # Gather all images currently in root 'images/' folder
    images_in_root = [
        f for f in os.listdir(images_dir)
        if f.endswith(img_extensions) and os.path.isfile(os.path.join(images_dir, f))
    ]

    # Gather all labels currently in root 'labels/' folder
    labels_in_root = [
        f for f in os.listdir(labels_dir)
        if f.endswith('.txt') and os.path.isfile(os.path.join(labels_dir, f))
    ]

    # Check if dataset is already split
    if len(images_in_root) == 0:
        print("No images found directly in the root 'images/' folder.")
        # Check if train/val/test folders exist and show stats
        subdirs = ['train', 'val', 'test']
        already_split = True
        stats = {}
        for s in subdirs:
            img_sub = os.path.join(images_dir, s)
            lbl_sub = os.path.join(labels_dir, s)
            img_cnt = len([f for f in os.listdir(img_sub) if f.endswith(img_extensions)]) if os.path.exists(img_sub) else 0
            lbl_cnt = len([f for f in os.listdir(lbl_sub) if f.endswith('.txt')]) if os.path.exists(lbl_sub) else 0
            stats[s] = (img_cnt, lbl_cnt)
            if img_cnt == 0:
                already_split = False

        if already_split:
            print("\nDataset seems to be already split:")
            for s, (img_cnt, lbl_cnt) in stats.items():
                print(f"  - {s.capitalize()}: {img_cnt} images, {lbl_cnt} labels")
            # Re-create/update yaml file just in case
            generate_data_yaml(base_dir)
            return
        else:
            print("Please make sure you have the image and label files placed in the 'images/' and 'labels/' root directories before running.")
            return

    print(f"Found {len(images_in_root)} images and {len(labels_in_root)} label files in root folders.")

    # Match images and labels based on base file name
    matched_pairs = []
    unmatched_images = []
    
    # Map label basenames to filenames for fast lookup
    label_map = {os.path.splitext(f)[0]: f for f in labels_in_root}

    for img_file in images_in_root:
        base_name = os.path.splitext(img_file)[0]
        if base_name in label_map:
            matched_pairs.append((img_file, label_map[base_name]))
        else:
            unmatched_images.append(img_file)

    # Find labels without images
    image_basenames = {os.path.splitext(f)[0] for f in images_in_root}
    unmatched_labels = [f for f in labels_in_root if os.path.splitext(f)[0] not in image_basenames]

    # Print match status/warnings
    print(f"Successfully matched {len(matched_pairs)} image-label pairs.")
    if unmatched_images:
        print(f"Warning: {len(unmatched_images)} images had no matching label files: {unmatched_images[:5]}...")
    if unmatched_labels:
        print(f"Warning: {len(unmatched_labels)} label files had no matching image files: {unmatched_labels[:5]}...")

    if not matched_pairs:
        print("Error: No matching image-label pairs found. Aborting.")
        return

    # Shuffle for split reproducibility (seed=42)
    random.seed(42)
    random.shuffle(matched_pairs)

    total_pairs = len(matched_pairs)
    train_end = int(0.7 * total_pairs)
    val_end = train_end + int(0.2 * total_pairs)

    train_pairs = matched_pairs[:train_end]
    val_pairs = matched_pairs[train_end:val_end]
    test_pairs = matched_pairs[val_end:]

    print(f"\nSplits distribution:")
    print(f"  - Train (70%): {len(train_pairs)} pairs")
    print(f"  - Validation (20%): {len(val_pairs)} pairs")
    print(f"  - Test (10%): {len(test_pairs)} pairs")

    # Define directories structure
    split_dirs = {
        'train': (os.path.join(images_dir, 'train'), os.path.join(labels_dir, 'train')),
        'val': (os.path.join(images_dir, 'val'), os.path.join(labels_dir, 'val')),
        'test': (os.path.join(images_dir, 'test'), os.path.join(labels_dir, 'test'))
    }

    # Ensure all directories exist
    for split, (img_path, lbl_path) in split_dirs.items():
        os.makedirs(img_path, exist_ok=True)
        os.makedirs(lbl_path, exist_ok=True)

    # Helper function to move files
    def move_pairs(pairs, split_name):
        img_dest_dir, lbl_dest_dir = split_dirs[split_name]
        for img_file, lbl_file in pairs:
            # Move image
            shutil.move(
                os.path.join(images_dir, img_file),
                os.path.join(img_dest_dir, img_file)
            )
            # Move label
            shutil.move(
                os.path.join(labels_dir, lbl_file),
                os.path.join(lbl_dest_dir, lbl_file)
            )

    # Move files to split folders
    print("\nMoving files to split directories...")
    move_pairs(train_pairs, 'train')
    move_pairs(val_pairs, 'val')
    move_pairs(test_pairs, 'test')
    print("Files successfully moved.")

    # Generate data.yaml
    generate_data_yaml(base_dir)

def generate_data_yaml(base_dir):
    """
    Generates data.yaml dynamically based on read classes.
    """
    yaml_path = os.path.join(base_dir, 'data.yaml')
    classes = read_classes(base_dir)

    # Sort classes by index to ensure proper order
    names_dict = {k: v for k, v in sorted(classes.items())}

    yaml_content = f"""# YOLOv8 Dataset Configuration
path: {base_dir}
train: images/train
val: images/val
test: images/test

names:
"""
    for idx, name in names_dict.items():
        yaml_content += f"  {idx}: {name}\n"

    with open(yaml_path, 'w') as f:
        f.write(yaml_content)
    print(f"\nCreated/updated YOLO dataset config at: {yaml_path}")

if __name__ == '__main__':
    main()
