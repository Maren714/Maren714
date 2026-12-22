# Lifestyle Fitness Center Management System

A command-line management system written in **Python using only the standard library** — a four-person course project.

My part: the **Front Desk** module in `Lifestyle_Fitness_Center.py`:

- new member registration (writes four data files), membership renewal, check-in and check-out;
- payment and receipt handling, attendance records, member list;
- input validation, ID generation, date checks, duplicate prevention, and error handling.

## Run it

```bash
python Lifestyle_Fitness_Center.py
```

On first run the script creates demo text data files in its own directory, then asks for a login. Demo accounts are defined in `setup_files()` in the source. The credentials are placeholders for a coursework exercise — this is **not** a production system.

## Notes

- Python 3, no third-party dependencies.
- Data is stored in pipe-delimited UTF-8 text files next to the script.
- The team's written report is not included here yet.
