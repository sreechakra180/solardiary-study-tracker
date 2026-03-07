# SolarDiary - AI-Driven Gamified Journaling Engine

An academic logging and gamified journaling engine that parses academic events and calculates emotional metrics using abstract factories and structured data models.

# Overview
Students struggle to track their academic progress, milestones, and emotional health across dense schedules. Traditional organizers are static lists that fail to provide insight into behavioral patterns. `SolarDiary` introduces an AI-driven journaling and logging system. Built in Python, it parses academic events (exams, study sessions, achievements) using structured schemas, calculates progress metrics, maps entries to emotional tones (e.g. motivated, frustrated, proud), and runs a gamified point-allocation algorithm to track academic engagement over time.

# Core Engineering Highlights
* **Abstract Log Parsing Engine**: Deploys object-oriented architecture (`diary_system.py`) to parse diverse event payloads (study durations, exam scores) into standard diary formats.
* **Behavioral Metric Calculators**: Evaluates data inputs to categorize sessions into specific emotional states and priority tiers.
* **Gamified Point Allocation**: Implements a rules-based scoring algorithm that awards progress points based on study achievements and task completions.
* **Relational JSON Exporter**: Exports session metrics to standardized JSON schemas, enabling easy integration with external databases.

# What Makes This Project Different
`SolarDiary` is built on strict OOP principles, using custom Enumerations (`DiaryEntryType`, `EmotionalTone`, `PriorityLevel`) and Dataclasses to guarantee data integrity. Instead of simple text files, it treats every daily log as a structured node, tracking study times, milestones, and emotional outcomes to create a clean timeline for behavioral analytics.

# System Architecture
```mermaid
graph TD
    Raw[Raw Event Input] --> |Parse Attributes| Parser[Log Parsing Engine]
    Parser --> |Compute Sentiment| ToneMapper[Emotional Tone Classifier]
    Parser --> |Evaluate Metrics| Scorer[Point Allocation Rules]
    ToneMapper & Scorer --> |Compile Node| DataNode[Structured Dataclass]
    DataNode --> |JSON Export| Storage[JSON Storage Files]
```
* **Ingestion Core**: Structured classes reading input dates, durations, and text.
* **Sentiment Mapper**: Logical classifications determining session emotional states.
* **Ledger Engine**: Computes progress scores and logs entries to JSON files.

# Tech Stack & Engineering Rationale
* **Python** -> Native support for structured dataclasses, abstract base classes, and JSON utilities.
* **Object-Oriented Design** -> Ensures high code extensibility and strict data validation rules.
* **Logging Libs** -> Comprehensive system execution auditing.

# Future Expansion
* **LLM Analysis Pipeline**: Connect the output JSON files to local LLMs to generate weekly behavioral summaries.
* **Dynamic Analytics UI**: Build a frontend dashboard to plot points, study hours, and emotional trends over time.

# Developer Notes
This logging engine was built to prototype gamified tracking systems. Iterative design replaced complex conditional chains with clean Object-Oriented design patterns, proving that structured data models are critical for behavioral tracking.
