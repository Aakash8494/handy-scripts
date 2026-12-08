import os
import json
import time
import shutil
from pathlib import Path

# ==============================================================================
# CONFIGURATION
# 1. Check File Explorer for the drive letter Windows assigns to your Seagate
#    drive (e.g., D:, E:, F:) and update DRIVE_LETTER below.
# 2. Set DRY_RUN = True first to preview changes safely without touching files.
# 3. Change to DRY_RUN = False only when you are ready to execute the moves.
# ==============================================================================
DRY_RUN = True
DRIVE_LETTER = "D:"  # <-- Update this if Windows assigns E:, F:, etc.

TARGET_DIR = Path(f"{DRIVE_LETTER}/out_dir_seg")

# Save the rollback log inside the same local folder as this script (your Git repo)
UNDO_LOG_PATH = Path(__file__).resolve().parent / "undo_moves.json"

# Small breather (in seconds) between each folder rename to pace metadata writes
MOVE_DELAY_SECONDS = 0.05

# Minimum free space (in MB) required on the external drive before making changes
MIN_FREE_SPACE_MB = 50

# Mapping of { "relative/course/path": "Creator Folder Name" }
COURSE_MAPPING = {
    "_AEM/adobe-experience-manager-65": "Jasvinder Singh Bhatia",
    "_AEM/adobe-experience-manager-advanced-concepts": "Nimith",
    "_AEM/adobe-experience-manager-developer-masterclass": "Nimith",
    "_GRAPHQL/graphql-with-react-course": "Stephen Grider",
    "_MANIFEST_AFFIRMATION_LOA/advanced-90-second-instant-manifestation-course-certificate": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/alchemyintensiveshadowworkcourse": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/belief-clearing-quest-learn-how-to-be-your-own-therapist": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/eq-crash-course": "Patricia Thompson",
    "_MANIFEST_AFFIRMATION_LOA/incomegoal": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/instant-manifestation": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/law-of-attraction-coach-practitioner-certification-course": "Graham Nicholls",
    "_MANIFEST_AFFIRMATION_LOA/law-of-attraction-course": "TJ Walker",
    "_MANIFEST_AFFIRMATION_LOA/law-of-attraction-life-coach-certification": "Joeel & Natalie Rivera",
    "_MANIFEST_AFFIRMATION_LOA/law-of-attraction-self-hypnosis-changing-limiting-beliefs": "Chris Spink",
    "_MANIFEST_AFFIRMATION_LOA/learn-to-fully-charge-your-work-life-by-tom-rath": "Tom Rath",
    "_MANIFEST_AFFIRMATION_LOA/master-your-emotions-uncertainty-stress-anxiety-and-fear": "Joeel & Natalie Rivera",
    "_MANIFEST_AFFIRMATION_LOA/positive-thought-healing": "Diane Flynn",
    "_MANIFEST_AFFIRMATION_LOA/powerful-vision-boards": "Gemma James",
    "_MANIFEST_AFFIRMATION_LOA/reiki-master-certification-energy-healing": "Melissa Crowhurst",
    "_MANIFEST_AFFIRMATION_LOA/remote-influencing": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/shadow-work-course": "_Unverified_Creator",
    "_MANIFEST_AFFIRMATION_LOA/the-chakra-system-master-class": "Alexander Fairman",
    "_MANIFEST_AFFIRMATION_LOA/the-complete-personal-development-course": "Paul Cline",
    "_MANIFEST_AFFIRMATION_LOA/the-ultimate-personal-breakthrough-programme-full-version": "Kain Ramsay",
    "_NEXT_JS/nextjs-ecommerce-course": "Brad Traversy",
    "_NEXT_JS/nextjs-react-the-complete-guide": "Maximilian Schwarzmuller",
    "_REACT/advanced-react": "Stephen Grider",
    "_REACT/big-react-js-course-with-ai-redux-router-tailwind-css": "_Unverified_Creator",
    "_REACT/complete-reactjs-masterclass": "Shubham Sarda",
    "_REACT/mastering-react-with-interview-questions-estore-project-nirmal-joshi": "Nirmal Joshi",
    "_REACT/react-interview-questions-coding-interview-2023": "Oleksandr Kocherhin",
    "_REACT/react-quick-understanding": "_Unverified_Creator",
    "_REACT/react-redux-tutorial": "Basir Jafarzadeh",
    "_REACT/react-state-management-mastering-redux-and-project": "_Unverified_Creator",
    "_REACT/react-testing-unit-testing-react-and-e2e-testing": "Oleksandr Kocherhin",
    "100-days-of-code": "Angela Yu",
    "architect-saas-applications-unique-challenges-solutions": "V2 Maestros LLC",
    "aws-certified-cloud-practitioner-new": "Stephane Maarek",
    "aws-certified-solutions-architect-associate-saa-c03": "Neal Davis",
    "become-a-java-full-stack-developer": "Madan Reddy",
    "build-blockchain-full-stack": "David Joseph Katz",
    "build-your-blockchain-az": "Hadelin de Ponteves & Kirill Eremenko",
    "data-structures-algorithms-javascript": "Scott Barrett",
    "deep-dive-ios-16-swiftui-programming": "_Unverified_Creator",
    "docker-kubernetes-the-practical-guide": "Maximilian Schwarzmuller",
    "ethereum-and-solidity-the-complete-developers-guide": "Stephen Grider",
    "fastapi-the-complete-course": "Eric Roby & Chad Darby",
    "frontend-architecture-and-patterns": "Tech Mentor",
    "go-the-complete-developers-guide": "Stephen Grider",
    "hands-on-machine-learning-without-writing-code": "Ram Prasad",
    "internationally-accredited-diploma-certificate-in-nutrition": "Akash Sehrawat",
    "ios-13-app-development-bootcamp": "Angela Yu",
    "javascript-interview-questions-coding-interview": "Oleksandr Kocherhin",
    "learn-git-and-github": "Ardit Sulce",
    "learn-to-code-with-rust": "Boris Paskhaver",
    "low-level-system-design": "_Unverified_Creator",
    "machinelearning": "Hadelin de Ponteves & Kirill Eremenko",
    "mastering-software-architecture-patterns-for-system-design": "Packt Publishing",
    "mastering-system-design-from-basics-to-cracking-interviews": "Rahul Rajat Singh",
    "microfrontend-course": "Stephen Grider",
    "navigating-office-politics": "Karlyn Borysenko",
    "nodejs-express-mongodb-bootcamp": "Jonas Schmedtmann",
    "nutrition-masterclass-build-your-perfect-diet-meal-plan": "Felix Harder",
    "playwright-tutorials-automation-testing": "Rahul Shetty",
    "rust-the-complete-developers-guide": "Stephen Grider",
    "saas-product-management": "Cole Mercer",
    "self-love-master-practitioner-mini-master-class-accredited": "_Unverified_Creator",
    "servicenow-itsm-from-0-to-hero": "_Unverified_Creator",
    "spring-5-with-spring-boot-2": "John Thompson",
    "spring-boot-using-intellij-build-a-real-world-project": "Faisal Memon",
    "system-design-interview-prep": "Frank Kane",
    "the-complete-ai-coding-course-2025-cursor-ai-v0-vercel": "Brendan Li",
    "the-complete-servicenow-system-administrator-course": "Mark Miller",
    "the-python-mega-course": "Ardit Sulce",
    "total-servicenow-developer-and-admin-course-with-javascript": "Uday Academy",
    "typescript-interview-questions-coding-interview": "Oleksandr Kocherhin",
    "typescript-the-complete-developers-guide": "Stephen Grider",
    "ultimate-rust-crash-course": "Nathan Stocks",
    "understand-javascript": "Anthony Alicea",
}

def organize():
    # Verify the external drive is connected and out_dir_seg exists
    if not TARGET_DIR.exists() or not TARGET_DIR.is_dir():
        print(f"[ABORT - PATH NOT FOUND] Could not find: {TARGET_DIR}")
        print(f"Check File Explorer to confirm whether your Seagate drive is mounted as {DRIVE_LETTER} or another letter.")
        return

    undo_log = []
    moved_count = 0
    skipped_count = 0
    target_drive = os.path.splitdrive(str(TARGET_DIR.resolve()))[0].upper()

    print(f"Target Directory: {TARGET_DIR}")
    print(f"Undo Log Path:    {UNDO_LOG_PATH}")
    print(f"Mode:             {'DRY RUN (No files will be moved)' if DRY_RUN else 'LIVE EXECUTION'}")

    # Check available free space on the Seagate drive
    _, _, free_bytes = shutil.disk_usage(TARGET_DIR)
    free_mb = free_bytes / (1024 * 1024)
    print(f"Drive Free Space: {free_mb:.1f} MB\n")

    if free_mb < MIN_FREE_SPACE_MB:
        print(f"[ABORT - LOW DISK SPACE] Less than {MIN_FREE_SPACE_MB} MB free on {target_drive}.")
        return

    for rel_src, creator in COURSE_MAPPING.items():
        src_path = TARGET_DIR / rel_src
        course_folder_name = src_path.name
        dest_dir = TARGET_DIR / creator
        dest_path = dest_dir / course_folder_name

        # 1. Check if source exists
        if not src_path.exists():
            print(f"[SKIP - NOT FOUND] {rel_src}")
            skipped_count += 1
            continue

        # 2. Prevent accidental overwrite if destination already exists
        if dest_path.exists():
            print(f"[SKIP - ALREADY EXISTS] {dest_path.relative_to(TARGET_DIR)}")
            skipped_count += 1
            continue

        # 3. Verify same drive letter (prevents slow cross-drive copying)
        src_drive = os.path.splitdrive(str(src_path.resolve()))[0].upper()
        if src_drive != target_drive:
            print(f"[ABORT - CROSS-DEVICE] {rel_src} ({src_drive}) is not on {target_drive}!")
            return

        print(f"{'[PLAN]' if DRY_RUN else '[MOVE]'} {rel_src}  -->  {creator}\\{course_folder_name}")

        if not DRY_RUN:
            dest_dir.mkdir(parents=True, exist_ok=True)
            os.rename(src_path, dest_path)
            undo_log.append({
                "target_dir": str(TARGET_DIR),
                "from": str(dest_path.relative_to(TARGET_DIR)),
                "to": str(src_path.relative_to(TARGET_DIR))
            })
            # Write progress directly to your local repo folder
            with open(UNDO_LOG_PATH, "w", encoding="utf-8") as f:
                json.dump(undo_log, f, indent=2)
            time.sleep(MOVE_DELAY_SECONDS)

        moved_count += 1

    # Clean up old category folders ONLY if they are completely empty
    if not DRY_RUN and undo_log:
        print(f"\nSaved rollback log to your repo: {UNDO_LOG_PATH}")
        old_categories = ["_AEM", "_GRAPHQL", "_MANIFEST_AFFIRMATION_LOA", "_NEXT_JS", "_REACT"]
        for cat in old_categories:
            cat_path = TARGET_DIR / cat
            if cat_path.exists() and cat_path.is_dir():
                # Ignore leftover macOS metadata files (.DS_Store) if present
                contents = [p for p in cat_path.iterdir() if p.name not in (".DS_Store", "Thumbs.db")]
                if not contents:
                    for meta_name in (".DS_Store", "Thumbs.db"):
                        meta_file = cat_path / meta_name
                        if meta_file.exists():
                            meta_file.unlink()
                    cat_path.rmdir()
                    print(f"[CLEANUP] Removed empty category folder: {cat}")

    print(f"\nSummary: {moved_count} {'planned' if DRY_RUN else 'moved'}, {skipped_count} skipped.")
    if DRY_RUN:
        print("Review the output above. To execute, open organize_courses.py and set DRY_RUN = False.")

if __name__ == "__main__":
    organize()
