# Evolutionary Cognition: Hunter-Gatherer Visuospatial Task

An interactive cognitive experiment built in Python (Tkinter) to test the Hunter-Gatherer Theory of Spatial Sex Differences (Silverman & Eals, 1992). This software contrasts visuomotor precision and latency times across two dynamic tasks designed to isolate evolutionary selective pressures.

## Context & Hypotheses
Evolutionary psychology posits that prehistoric survival roles exerted distinct selective pressures on human brain development. This project digitizes that premise to evaluate two core hypotheses:
* **Gathering Phase (Feature Search):** Evaluates static visual discrimination and spatial memory by measuring the latency in finding a subtle target among static distractors.
* **Hunting Phase (Visuomotor Tracking):** Measures motor agility, reaction time, and trajectory interception of a fast-moving, erratic target.

## Software Architecture
The application relies on a modular State Controller pattern to ensure experimental purity:
* **Deterministic Randomization:** A unique seed is derived from the participant ID (CRC32, stable across runs and machines), so the same ID always yields the same game order and the same trial sequence while avoiding carryover effects. Decorative elements (e.g. bush leaves, scenery) use their own RNG and never consume the seeded sequence.
* **Automated Fatigue Management:** Mandatory rest periods (1 and 2 minutes) trigger automatically after a set number of trials to mitigate cognitive load.
* **Asynchronous Logging:** Secure, append-only data registration prevents data loss during execution.

## Installation & Execution
Requires **Python 3.x** and the standard `tkinter` library. No external dependencies are needed for the core experiment.

1. Clone the repository:
   ```bash
   git clone [https://github.com/YOUR_USERNAME/hunter-gatherer-task.git](https://github.com/YOUR_USERNAME/hunter-gatherer-task.git)

2. Navigate to the project directory and run the main module:
   ```bash
   python main.py

3. Access the settings menu from the initial screen to configure stimulus size, target velocity, trials per block and practice trials before registering a participant.

## Session Flow & Familiarization Phase
The registration form also asks which input device the participant will use (`Dispositivo`: mouse / touchpad), since it affects latency, especially in the hunting task. After registration, the participant is asked whether they have played these games before:
* **No** → the familiarization phase starts automatically.
* **Yes** → they choose whether to do the familiarization phase.

The familiarization phase (`familiarizacion.py`) presents both game modes, shows illustrated instructions for each one and runs 10 practice trials per game (configurable), in the same order the participant will play them, with brief correct/incorrect feedback after each trial. Practice trials are **not** written to the CSV; the `Practica` column records whether the participant completed the familiarization phase (1) or skipped it (0). The global RNG is re-seeded with the participant's seed right before the experiment, so game order and trial sequences are identical whether or not practice was done.

## Windows Executable (for remote participants)
Participants can run the experiment without installing Python:

1. On a Windows PC with Python installed, double-click `build_exe.bat` (or run it from the project folder).
2. The executable is created at `dist/CazaRecoleccion.exe`. Send it to participants (zipped, together with the instructions file).

When running as an executable, results are saved to `Documents/Resultados Caza-Recoleccion/resultados_[ID].csv`. The final screen shows the file name, its folder and an "open folder" button so participants can send it back. Unexpected errors are shown on screen and logged to `registro_errores.txt` in the same folder. Note: the executable is unsigned, so Windows SmartScreen may show a warning ("More info" → "Run anyway").

## Data Privacy & Output
To comply with strict data privacy standards, all participant records and statistical analysis scripts are strictly excluded from version control via .gitignore.

Outputs are generated locally as individual resultados_[ID].csv files, structuring the data as follows for subsequent T-test and correlation analysis:
   ```bash
ID_Participante | Genero | Semilla | Juego | Bloque | Intento | Precision | Latencia_ms | Horas_Juego_Semana | Dispositivo | Practica
