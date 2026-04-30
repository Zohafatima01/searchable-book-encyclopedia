# Object-Oriented Design Patterns for SBB Project

**Presented to:** SBB Owners & ADS Senior Developers  
**Topic:** Scalable Design Patterns for Future Phases  

---

## 1. Introduction
This presentation outlines the key Object-Oriented Design Patterns selected for the implementation of the SBB Comic Encyclopedia. These patterns ensure the software is maintainable, scalable, and robust enough to handle future requirements such as XML data loading and advanced search capabilities.

---

## 2. Singleton Pattern
**Where:** `ComicInventory`
**Why:**
- Ensures there is only **one** instance of the comic inventory in memory.
- Prevents multiple copies of the large 70MB dataset from consuming excessive RAM.
- Provides a global access point for all parts of the application (Search, UI, Filtering) to access the same data.

**Code Example:**
```python
class ComicInventory:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ComicInventory, cls).__new__(cls)
        return cls._instance
```

---

## 3. Strategy Pattern
**Where:** Phase 2 - Data Loading (XML, CSV, Web)
**Why:**
- Allows the application to switch between different data loading algorithms at runtime.
- We can add new formats (e.g., JSON, SQL Database) without modifying the core `ComicInventory` class.
- Adheres to the Open/Closed Principle (Open for extension, closed for modification).

**Scenario:**
- `CSVStrategy`: Loads the current `names.csv`.
- `XMLStrategy`: Loads future XML files from publishers.

---

## 4. Observer Pattern
**Where:** Phase 2 - Notifications (>100 Requests)
**Why:**
- Defines a one-to-many dependency between objects.
- When a `ComicBook` (Subject) is searched, it updates its count.
- When the count hits 100, it automatically notifies the `ManagerNotificationSystem` (Observer) without the comic logic needing to know *how* the notification is sent (email, SMS, log).

---

## 5. Builder Pattern
**Where:** Phase 2 - Advanced Search
**Why:**
- Simplifies the construction of complex objects or queries.
- Users may search by "Author" AND "Year" AND "Genre".
- The Builder pattern allows us to step-by-step construct this complex query in a readable and manageable way, avoiding "telescoping constructor" anti-patterns.

---

## 6. Conclusion
By adopting these industry-standard patterns, we ensure that the SBB Encyclopedia is not just a temporary prototype but a solid foundation for a long-term commercial product.
- **Maintainability**: Easy to fix bugs.
- **Scalability**: Easy to add new features (Phase 2).
- **Performance**: Optimized memory usage (Singleton).
