
# Life Simulation

A Python-based simulation that models the behavior and interactions of autonomous creatures in a virtual ecosystem.

## Overview

This project simulates the lives of creatures with procedurally-generated names who interact with each other. Each creature has individual preferences, relationships, and status that influences their survival and actions.

## Features

- **Procedural Name Generation**: Creatures are named using randomly combined morphemes
- **Dynamic Behavior**: Creatures develop preferences for activities as they age
- **Social Interactions**: Creatures form relationships through conversation and conflict
- **Reproduction System**: Creatures can reproduce, creating offspring with split health
- **Health & Aging**: Health and age affect creature behavior and survival
- **Cooking Mechanic**: Creatures can conjure food of varying qualities with different ingredients
- **Detailed Logging**: Complete simulation logs track all events and creature states

## How It Works

The simulation runs for a configurable number of years, with each creature performing random actions based on their weighted preferences:

- **0-2 years**: Focus on eating and sleeping
- **3+ years**: Begin social interactions (talking)
- **10+ years**: Learns to cook
- **18+ years**: Can reproduce
- **20+ years**: May attack other creatures

## Running the Simulation

```bash
python main.py
```

Results are logged to `life.log` with creature statistics saved at the end.

## Configuration

Edit `config.py` to adjust:
- `INITIAL_CREATURES_AMT`: Number of starting creatures (default: 3)
- `YEARS_TO_SIMULATE`: Duration of simulation (default: 100)
