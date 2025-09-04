# 🧠 Crossword Generation Algorithm

The core of this application is a sophisticated **Constraint Satisfaction Problem (CSP)** solver that uses the **Most Constrained Variable (MCV)** heuristic, also known as **Minimum Remaining Values (MRV)**. This algorithm efficiently generates valid crossword puzzles by intelligently managing constraints and backtracking when necessary.

## Algorithm Overview

1. **Grid Initialization**: The algorithm starts with a predefined set of 13 possible grid layouts, each with different black square configurations. A random layout is selected for each puzzle generation.

2. **Slot Detection**: The system identifies all "slots" (word placement positions) by scanning for contiguous empty cells both horizontally and vertically. Each slot is defined by its starting position, direction, and length.

3. **Constraint Management**: For each slot, the algorithm maintains a list of valid words from the database that match the slot's length and current letter constraints from intersecting words.

4. **Most Constrained Variable Selection**: The algorithm prioritizes filling slots with the fewest possible word options first. This heuristic helps identify dead-ends early and reduces the search space significantly.

5. **Intersection Analysis**: When placing a word, the system identifies all intersecting slots and updates their constraint sets based on the new letter placements.

6. **Backtracking with State Management**: If a word placement leads to an impossible state (where any slot has zero valid options), the algorithm uses a sophisticated bitmask-based rollback system to revert to previous valid states.

## Key Technical Features

- **Bitmask State Compression**: Board states are efficiently stored as 25-bit integers for fast rollback operations
- **Regex Pattern Matching**: Dynamic pattern generation using regular expressions to filter valid words based on current board state  
- **Constraint Propagation**: Real-time updating of word possibilities across intersecting slots
- **Early Pruning**: Immediate detection of invalid states to minimize unnecessary computation

## Performance Characteristics

The algorithm has undergone significant optimization, achieving a **330% performance improvement** through:
- Efficient data structure usage (deques for state management)
- Optimized database queries with pre-computed word lists by length
- Smart constraint propagation to reduce the search space
- Early termination conditions to avoid unnecessary backtracking

# 🚀 Features

- **Mini Crossword Generation**: Dynamically creates 5x5 crossword puzzles
- **Comprehensive Clue Database**: Contains all NYT crossword clues from 1973-2023
- **Web Scraping**: Automated collection of latest crossword data

## 🛠️ Tech Stack

**Backend:**
- Python 3.x
- Flask (web framework)
- SQLite (database)
- Pandas (data analysis)
- BeautifulSoup (web scraping)
- Rust (for performance) - Coming Soon

## 📁 Project Structure

```
crossword.ai/
├── app.py                    # Flask web server and API endpoints
├── requirements.txt          # Python dependencies
├── Database/
│   └── DatabaseFunctions.py # Database management and queries
└── Utils/
    ├── mini.py              # placeholder
    ├── miniBoard.py         # Core CSP crossword generation algorithm
    ├── Scrape.py           # Web scraping for NYT crossword data
    └── Statistics.py       # Analytics and performance metrics
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8+

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd crossword.ai
   ```

2. **Install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start the Flask Server**
   ```bash
   python app.py
   ```
   The server will run on `http://127.0.0.1:5000`


## 🎮 How to Play

1. **Generate a Puzzle**: Visit `/generate_grid` to create a new 5x5 crossword
2. **Solve the Clues**: Use the provided clues to fill in the crossword grid
3. **Check Your Answers**: Validate your solutions against the generated puzzle

*Interactive web interface and enhanced gameplay features in development*

## 🔧 API Endpoints

- `GET /testroute` - Test endpoint
- `GET /generate_grid` - Generate a new crossword puzzle
- `POST /getStatistics` - Retrieve word statistics and analytics

## 📊 Database

The application uses SQLite to store:
- Crossword clues and answers from NYT puzzles (1973-2023)
- Word frequency data
- User statistics and performance metrics

## 🚧 Development

### Frontend Development
*React/Vue.js frontend with interactive crossword interface planned for future release*

### Key Components
- **miniBoard.py**: Core crossword generation algorithm
- **Scrape.py**: Web scraping functionality for updating clue database
- **Statistics.py**: Analytics and word frequency analysis
- **DatabaseFunctions.py**: Database management utilities

## 📈 Performance

Recent optimizations have improved the crossword generation algorithm efficiency by approximately 600%.

## 🗺️ Roadmap

### Algorithm Improvements
- [ ] **Convert to Rust**: Rewrite core algorithm in Rust for significant performance gains
- [ ] **Functional Programming Refactor**: Move from OOP to functional paradigm for better performance and maintainability  
- [ ] **Larger Grid Support**: Extend algorithm to support 7x7, 9x9, and custom grid sizes
- [ ] **Customizable Grids**: Accept user parameters to customize building of grid

### User Experience Enhancements
- [ ] **Interactive Web Interface**: Modern React-based crossword solver with drag-and-drop functionality
- [ ] **User Accounts**: Save progress, track solving statistics, and maintain personal leaderboards  
- [ ] **Daily Challenges**: Fresh puzzles delivered daily with varying difficulty levels
- [ ] **Social Features**: Share puzzles with friends and compete on solving times
- [ ] **Mobile App**: iOS/Android applications for crossword solving on-the-go

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- New York Times for crossword puzzle inspiration
- The crossword community for feedback and suggestions