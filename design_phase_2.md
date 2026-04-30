# Phase 2 Design Document - SSB Comic Encyclopedia

## 1. Overview
This document outlines the design for Phase 2 requirements, focusing on scalability, advanced search capabilities, and user engagement features.

## 2. Dynamic Data Loading (Strategy Pattern)
**Requirement:** Support XML loading and multiple internet sources.

**Design:**
We will use the **Strategy Pattern** to handle different file formats (CSV, XML, JSON).
- `DataLoader` (Interface): Defines `load(source)` method.
- `CSVLoader` (Concrete Strategy): Implements loading for CSV.
- `XMLLoader` (Concrete Strategy): Implements loading for XML.
- `WebLoader` (Concrete Strategy): Fetches data from URLs.

**Class Structure:**
```mermaid
classDiagram
    class ComicInventory {
        +load_data(strategy: DataLoader, source: str)
    }
    class DataLoader {
        <<interface>>
        +load(source)
    }
    class CSVLoader {
        +load(source)
    }
    class XMLLoader {
        +load(source)
    }
    ComicInventory --> DataLoader
    DataLoader <|-- CSVLoader
    DataLoader <|-- XMLLoader
```

### 2.1 Intelligent Data Routing (Factory Pattern)
**Requirement:** Load the "most appropriate CSV file" based on search parameters.

**Design:**
- `DataRouter`: Analyzes the search query (e.g., specific columns requested).
- **Logic:**
    - If `query.type == 'Title'`, return `names.csv`.
    - If `query.type == 'Publisher'`, return `publishers.csv`.
    - If `query.type == 'Imprint'`, return `imprints.csv`.
- This ensures we don't load unnecessary data files, optimizing memory usage.

## 3. Search & Advanced Search (Builder Pattern)
**Requirement:** 
- Search by classification, names, titles, topics.
- Advanced search with multiple parameters (author + year + genre + etc).

**Design:**
We will use the **Builder Pattern** to construct complex search queries.
- `SearchQueryBuilder`: Allows step-by-step construction of a query.
- Methods: `with_author()`, `with_year()`, `with_genre()`, `with_topic()`.
- `ComicSearcher`: Executes the built query against the inventory.

## 4. Search List / Favorites (Memento/Command Pattern)
**Requirement:** Save searched items to a 'search list'. Cleared on exit.

**Design:**
- A simple `SearchList` class maintained in the `ComicInventory` or a `UserSession` object.
- **Methods:** `add_to_list(comic)`, `remove_from_list(comic)`, `get_list()`, `clear_list()`.
- Since no account is created, this list resides in volatile memory (RAM) and naturally clears when the program closes.

## 5. Notifications (>100 Requests) (Observer Pattern)
**Requirement:** Notify SBB if a comic receives >100 search requests.

**Design:**
We will use the **Observer Pattern**.
- **Subject:** `ComicBook` (tracks its own request count).
- **Observer:** `NotificationService`.
- **Logic:** Every time a comic is "viewed" or "searched", a counter increments. If `count == 100`, it notifies the observer.

**Flow:**
1. User searches for "Batman".
2. `Batman` object increments `search_count`.
3. If `search_count > 100`, `Batman` calls `notify_observers()`.
4. `NotificationService` logs the alert or sends an email to SBB owners.
