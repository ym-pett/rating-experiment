import secrets
from pathlib import Path
import argparse
import csv
import numpy as np
import pandas as pd
import random

PARTICIPANT = "mp"

audio_dir = Path("../recordings_wav/")
conditions_file = Path(f"../conditions/conditions_{PARTICIPANT}.csv")
reliability_file = Path(f"../conditions/reliability_{PARTICIPANT}.csv")


def load_conditions_file(conditionsfile_path: Path) -> list[list[str]]:
    if not conditionsfile_path.exists():
        print(f"No conditions file for {PARTICIPANT} yet")

    #TODO: build in logic for if file already exists, its own function

    with open(conditionsfile_path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        # still need to get rid of pesky /test files that crept in for mp..
        lines = [ln for ln in reader if 'test' not in ln[4]]
        return lines


def subsample(conditionsfile_content: list[list[str]]) -> list[str]:
    sample_no = int(len(conditionsfile_content) * 0.2)
    sample = random.sample(conditionsfile_content, sample_no)
    file_list = [i[4] for i in sample]
    return file_list


def list_audio_files(audio_dir: Path) -> list[str]:
    return sorted(str(p.relative_to(audio_dir)) for p in audio_dir.glob("*.wav"))


def build_conditions(
    files: list[str], participant: str, n_sessions: int, seed: int
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    shuffled = rng.permutation(files)
    chunks = np.array_split(shuffled, n_sessions)
    return pd.DataFrame(
        [
            {
                "participant": participant,
                "round": "rating",
                "session": session,
                "position": position,
                "audio_file": audio_file,
                "seed": seed
            }
            for session, chunk in enumerate(chunks, start=1)
            for position, audio_file in enumerate(chunk.tolist(), start=1)
        ]
    )


def save_conditions(conditions: pd.DataFrame, path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"{path} already exists; refusing to reshuffle")
    path.parent.mkdir(parents=True, exist_ok=True)
    conditions.to_csv(path, index=False)


def main(audio_dir: Path, output_path: Path, n_sessions: int ,participant: str, seed: int) -> None:
    audio_list = list_audio_files(audio_dir)
    breakpoint()
    conditions = build_conditions(audio_list, participant=participant,n_sessions=n_sessions, seed=seed)
    save_conditions(conditions, Path(conditions_file))



if __name__ == "__main__":
    seed = secrets.randbits(32)

    parser = argparse.ArgumentParser()
    parser.add_argument('--reliability', type=str)
    args = parser.parse_args()

    if args.reliability == 'yes':
        print(f'building reliability set for participant {PARTICIPANT}')
        csv_content = load_conditions_file(conditions_file)
        sample = subsample(csv_content)
        reliab = build_conditions(files=sample, participant=PARTICIPANT, n_sessions=2, seed=seed)
        save_conditions(conditions=reliab, path=reliability_file)

    else:
        print(f"launched conditions builder for participant: {PARTICIPANT}!")
        main(audio_dir=audio_dir, output_path=conditions_file, n_sessions=8, participant=PARTICIPANT, seed=seed)