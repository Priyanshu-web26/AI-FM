CATEGORIES = {"technical": "Technical Skills", "communication": "Communication Skills",
              "problem": "Problem-Solving Skills", "aptitude": "Aptitude Assessment"}

QUESTIONS = {
    "technical": [
        ("Which data structure follows FIFO order?", ["Stack", "Queue", "Tree", "Graph"], 1),
        ("Which SQL clause filters rows after grouping?", ["WHERE", "ORDER BY", "HAVING", "LIMIT"], 2),
        ("Time complexity of binary search?", ["O(n)", "O(1)", "O(n log n)", "O(log n)"], 3),
        ("Which HTTP method normally creates a resource?", ["POST", "GET", "DELETE", "HEAD"], 0),
    ],
    "communication": [
        ("Best start for a professional email asking for help?",
         ["Hey you", "Only the question", "A long story first", "A clear greeting and a short purpose"], 3),
        ("A teammate misses a deadline. Best first step?",
         ["Ask privately what blocked them", "Complain to everyone", "Do nothing", "Take over silently"], 0),
        ("Active listening means:",
         ["Planning your reply meanwhile", "Interrupting to help", "Full attention and confirming understanding",
          "Checking your phone"], 2),
        ("Most effective interview answer style?",
         ["Structured answer with a real example", "One-word answers", "A memorised script", "Blaming past employers"], 0),
    ],
    "problem": [
        ("Next number: 2, 6, 12, 20, ?", ["28", "32", "24", "30"], 3),
        ("A program crashes only on large input. First step?",
         ["Rewrite everything", "Reproduce with a smaller failing case and read logs", "Ignore it", "Restart the computer"], 1),
        ("6 people finish a task in 10 days. Days for 12 people?", ["20", "12", "5", "8"], 2),
        ("Best way to handle a large problem?",
         ["Break it into smaller parts", "Start coding at once", "Wait for help", "Pick randomly"], 0),
    ],
    "aptitude": [
        ("What is 15% of 240?", ["30", "24", "32", "36"], 3),
        ("A train covers 120 km in 2 hours. Speed in km/h?", ["50", "70", "60", "80"], 2),
        ("If 3x + 5 = 20, then x = ?", ["5", "3", "15", "25"], 0),
        ("Larger part when 50 is split in ratio 2:3?", ["20", "25", "30", "35"], 2),
    ],
}

# Existing assessments keep their IDs, questions and score history.
GENERAL = tuple(CATEGORIES)
TOPICS = {
    "technical": ["Queues", "SQL grouping", "Binary search", "HTTP methods"],
    "communication": ["Professional email", "Team feedback", "Active listening", "Interview structure"],
    "problem": ["Patterns", "Debugging", "Work rates", "Decomposition"],
    "aptitude": ["Percentages", "Rates", "Algebra", "Ratios"],
}
PRACTICE = {
    "technical": "Build a task list with a database and explain how a new task gets saved.",
    "communication": "Record a 90-second project pitch. Ask a friend to repeat your main point.",
    "problem": "Break a failing task into small steps and write down the first step that fails.",
    "aptitude": "Compare two monthly budgets using percentages and ratios. Check each calculation.",
}


def skill(key, name, practice, items):
    CATEGORIES[key] = name
    PRACTICE[key] = practice
    TOPICS[key] = [topic for topic, *_ in items]
    QUESTIONS[key] = [(q, choices, right) for _, q, choices, right in items]


skill("coding", "Programming fundamentals",
      "Write a function that counts repeated words. Test empty input and mixed case.", [
    ("Loops", "A loop adds each number in [2, 4, 6] to a total starting at 1. What is the final total?",
     ["12", "13", "11", "48"], 1),
    ("Function returns", "What does a return statement normally do inside a function?",
     ["Restarts the loop", "Prints a value", "Ends the call and passes a result back", "Creates a global variable"], 2),
    ("Object-oriented programming", "Which principle keeps internal state behind a public interface?",
     ["Encapsulation", "Recursion", "Iteration", "Inheritance"], 0),
    ("Boundary cases", "You need the largest value in a non-empty list that may contain only negative numbers. How should you initialise the maximum?",
     ["Zero", "The length of the list", "One", "The first value"], 3),
])

skill("dsa", "Data structures & algorithms",
      "Implement a queue and a stack. Trace the order of three inserts and two removals.", [
    ("Hash maps", "Which structure is designed for fast lookup of a student by a unique ID?",
     ["Linked list", "Stack", "Hash map", "Queue"], 2),
    ("Search complexity", "Which search repeatedly halves a sorted array?",
     ["Binary search", "Linear search", "Breadth-first search", "Depth-first search"], 0),
    ("Stacks", "An editor needs to undo the most recent change first. Which structure fits?",
     ["Queue", "Stack", "Set", "Min-heap"], 1),
    ("Graph traversal", "Which traversal finds a shortest path by edge count in an unweighted graph?",
     ["Depth-first search", "In-order traversal", "Binary search", "Breadth-first search"], 3),
])

skill("sql", "SQL & databases",
      "Create customers and orders tables. Join them and report total spend per customer, including customers with no orders.", [
    ("Joins", "Which join keeps all customers, including those without orders, when customers is the left table?",
     ["INNER JOIN", "CROSS JOIN", "LEFT JOIN", "RIGHT JOIN"], 2),
    ("Aggregation", "Which clause groups sales rows by city before calculating SUM(amount)?",
     ["GROUP BY city", "ORDER BY city", "WHERE city", "LIMIT city"], 0),
    ("Null values", "How do you find rows with a missing phone value in standard SQL?",
     ["phone = NULL", "phone = 0", "phone LIKE NULL", "phone IS NULL"], 3),
    ("Primary keys", "Which property must a primary key have?",
     ["Always a number", "Unique and non-null", "Always generated automatically", "Always one column"], 1),
])

skill("git", "Git & collaboration",
      "Create a feature branch, commit one change and open a pull request with test steps.", [
    ("Staging", "Which command stages changes to app.js for a commit?",
     ["git add app.js", "git log app.js", "git status", "git diff app.js"], 0),
    ("Branching", "How can you work on a feature independently of the main branch?",
     ["Rename the repository", "Create a feature branch", "Only edit the README", "Change your Git username"], 1),
    ("Review", "What helps a reviewer verify a pull request?",
     ["A title without context", "Unrelated changes", "A description and steps to test", "A screenshot of the file list"], 2),
    ("Conflicts", "Two branches changed the same line differently. What should you do before completing the merge?",
     ["Always choose the newest change", "Ignore the conflict markers", "Rename the branches", "Reconcile both changes and run tests"], 3),
])

skill("web", "HTML & CSS",
      "Build a responsive profile card with semantic HTML, a labelled form and a layout that fits a phone.", [
    ("Semantic HTML", "Which element represents the main navigation links?",
     ["nav", "aside", "span", "article"], 0),
    ("Responsive layouts", "What lets CSS change a layout according to viewport width?",
     ["A title tag", "An HTML comment", "A media query", "A font file"], 2),
    ("Box model", "What creates space between an element’s content and border?",
     ["Margin", "Padding", "Outline", "Gap between grid items"], 1),
    ("Form accessibility", "How should a visible label be linked to its input in HTML?",
     ["Match their colors", "Use a placeholder only", "Use the same class", "Match label for to input id"], 3),
])

skill("js", "JavaScript & React",
      "Build a searchable list in React. Show loading, empty and error states.", [
    ("Array methods", "Which array method returns a new array containing only matching elements?",
     ["map", "filter", "forEach", "join"], 1),
    ("Async operations", "What represents the eventual result of an asynchronous operation in JavaScript?",
     ["A selector", "A stylesheet", "A Promise", "An array index"], 2),
    ("Component state", "Which React hook stores a value whose updates can trigger a re-render?",
     ["useState", "useRef", "useMemo", "useId"], 0),
    ("List rendering", "Which key is best for items that can be reordered?",
     ["A random number each render", "The list length", "The current index", "A stable, unique item ID"], 3),
])

skill("api", "Backend APIs",
      "Build a book catalogue API. Test a valid request, a missing book and an invalid title.", [
    ("HTTP methods", "Which HTTP method is normally used to read one existing book?",
     ["DELETE", "POST", "GET", "PATCH"], 2),
    ("Response codes", "Which status indicates that a new resource was created successfully?",
     ["201", "301", "404", "500"], 0),
    ("Pagination", "How can a list endpoint avoid returning a million rows in one response?",
     ["Increase the font size", "Sort alphabetically", "Rename the endpoint", "Paginate the results"], 3),
    ("Input validation", "Where must an API check that a requested quantity is positive?",
     ["Only in the browser", "On the server before saving", "Only in the README", "After generating the invoice"], 1),
])

skill("mobile", "Mobile development",
      "Build a notes screen that keeps a draft after rotation and lets users read saved notes offline.", [
    ("Local storage", "How can a notes app display saved notes without a connection after restart?",
     ["Persist notes on the device", "Keep them only in memory", "Fetch them again on launch", "Use a loading spinner"], 0),
    ("UI performance", "What keeps an interface responsive during a long download?",
     ["Block the main thread", "Increase the text size", "Run the download asynchronously", "Refresh the screen continuously"], 2),
    ("List performance", "Which approach suits a scrolling list with thousands of items?",
     ["Draw all items at launch", "Render visible items and reuse views", "Use full-size images for thumbnails", "Disable scrolling"], 1),
    ("Screen state", "How should a form behave when a user rotates the phone?",
     ["Submit automatically", "Discard input", "Close the app", "Preserve the draft"], 3),
])

skill("python", "Python for data",
      "Load a CSV in pandas, clean missing values and calculate a grouped summary.", [
    ("Dictionaries", "Which Python type maps keys to values?", ["list", "tuple", "dict", "set"], 2),
    ("Data loading", "Which pandas call reads a comma-separated file into a DataFrame?",
     ["pd.read_csv(path)", "pd.concat(path)", "pd.DataFrame.to_csv(path)", "pd.isna(path)"], 0),
    ("Missing data", "Which pandas expression counts missing values per column?",
     ["df.shape", "df.isna().sum()", "df.head()", "df.columns"], 1),
    ("Filtering", "Which expression selects only rows where the score column is above 80?",
     ["df.head(80)", "df['score'].mean()", "df.sort_values('score')", "df[df['score'] > 80]"], 3),
])

skill("stats", "Statistics",
      "Compare mean and median for ten salaries, add one extreme value and explain the change.", [
    ("Central tendency", "Which measure of centre is less affected by one extreme salary?",
     ["Mean", "Median", "Range", "Variance"], 1),
    ("Sampling", "Which approach helps reduce selection bias in a campus survey?",
     ["Only ask your friends", "Survey one class", "Randomly sample across the student roster", "Ask only club leaders"], 2),
    ("Correlation", "Sales and temperature rise together. What can you conclude from this alone?",
     ["They are positively associated", "Temperature definitely causes sales", "Sales cause temperature changes", "They are independent"], 0),
    ("Variation", "Which statistic describes the spread of values in the same units as the observations?",
     ["Sample size", "Mean", "Mode", "Standard deviation"], 3),
])

skill("sheets", "Excel & spreadsheets",
      "Clean a sales sheet, look up product names by ID and make a monthly pivot table.", [
    ("Absolute references", "Which reference fixes both the column and row when a formula is copied?",
     ["A1", "$A1", "$A$1", "A$1"], 2),
    ("Pivot tables", "Which spreadsheet tool quickly summarises revenue by region and month?",
     ["Spell check", "Pivot table", "Freeze panes", "Find and replace"], 1),
    ("Lookups", "Which function can return a product name for a matching product ID?",
     ["XLOOKUP", "ROUND", "AVERAGE", "LEN"], 0),
    ("Conditional counts", "Which formula counts cells in A1:A20 equal to Paid?",
     ['=SUM(A1:A20)', '=COUNT(A1:A20)', '=COUNTA(A1:A20)', '=COUNTIF(A1:A20,"Paid")'], 3),
])

skill("viz", "Data visualisation",
      "Chart a monthly trend and a category comparison. Add units and one takeaway to each chart.", [
    ("Time series", "Which chart best shows a monthly trend over two years?",
     ["Pie chart", "Line chart", "Single number", "Word cloud"], 1),
    ("Scales", "What baseline normally avoids exaggerating differences in a bar chart?",
     ["The smallest value", "The median", "Zero", "The highest value"], 2),
    ("Relationships", "Which chart shows the relationship between two continuous variables?",
     ["Scatter plot", "KPI card", "Pie chart", "Stacked categories"], 0),
    ("Accessibility", "How can a line chart remain readable for people who cannot distinguish its colours?",
     ["Remove all labels", "Use more colours", "Reduce contrast", "Add distinct line styles and direct labels"], 3),
])

skill("ml", "Machine learning",
      "Train a simple classifier on a public dataset. Compare against a baseline on unseen data.", [
    ("Supervised learning", "Which task predicts a category from labelled examples?",
     ["Clustering", "Dimensionality reduction", "Classification", "Sorting"], 2),
    ("Overfitting", "A model scores 99% on training data and 58% on similar unseen data. What is a likely cause?",
     ["Overfitting", "Perfect generalisation", "Too few predictions", "High test accuracy"], 0),
    ("Evaluation", "What is the main purpose of a held-out test set?",
     ["Choose features repeatedly", "Estimate performance on unseen data", "Train more epochs", "Replace missing labels"], 1),
    ("Preprocessing", "Which dataset should be used to fit a feature scaler before evaluating a model?",
     ["All data together", "Only test data", "A single test row", "Only training data"], 3),
])

skill("cloud", "Cloud infrastructure",
      "Draw a web app deployment with two servers, a load balancer and file storage. Explain what happens if one server stops.", [
    ("Object storage", "Which service suits a collection of user-uploaded images?",
     ["Job scheduler", "Load balancer", "Message queue", "Object storage"], 3),
    ("Scaling", "What is horizontal scaling?",
     ["Adding CPU to one server", "Adding more instances", "Increasing one disk size", "Changing a file format"], 1),
    ("Traffic distribution", "What distributes incoming requests among healthy servers?",
     ["A load balancer", "A backup archive", "A compiler", "An image editor"], 0),
    ("Availability", "What helps an app keep running during a failure in one availability zone?",
     ["Keep a single instance", "Use only local memory", "Run replicas across zones", "Disable health checks"], 2),
])

skill("devops", "Containers & CI/CD",
      "Package a small app in a container and run its tests automatically on each pull request.", [
    ("Containers", "Which file usually describes how to build a Docker image?",
     ["Dockerfile", "README", "requirements.txt", "index.html"], 0),
    ("Continuous integration", "Which action is a typical continuous integration step?",
     ["Writing annual reports", "Waiting for release day", "Running automated tests on each change", "Editing production data by hand"], 2),
    ("Releases", "What does rolling back a deployment mean?",
     ["Increasing traffic", "Restoring a previously working version", "Merging every branch", "Skipping failed tests"], 1),
    ("Monitoring", "Which metric directly shows how long requests take?",
     ["Build count", "Repository size", "Number of commits", "Request latency"], 3),
])

skill("qa", "Software testing",
      "Write test cases for a registration form. Include expected results, boundary values and a reproducible bug report.", [
    ("Boundaries", "An age field accepts 18 to 60 inclusive. Which set tests both boundaries and the values just outside them?",
     ["20, 30, 40", "17, 18, 60, 61", "18, 35, 60", "0, 99"], 1),
    ("Defect reports", "What makes an unexpected result easiest to reproduce?",
     ["Only a severity label", "A developer name", "Only a feature title", "Steps, environment, expected and actual results"], 3),
    ("Regression", "What checks whether a recent change broke previously working features?",
     ["Regression testing", "A design review", "A product survey", "A cost estimate"], 0),
    ("Unit tests", "What should a focused unit test typically exercise?",
     ["Every release together", "A complete user journey", "One small unit of behaviour", "Real production traffic"], 2),
])

skill("design", "Interface design",
      "Design a sign-up screen with a clear hierarchy. Include keyboard focus and error states.", [
    ("Visual hierarchy", "How can you make a primary action easier to find?",
     ["Use identical emphasis everywhere", "Hide the label", "Give the primary action distinct visual emphasis", "Add several unrelated banners"], 2),
    ("Design systems", "What helps buttons stay consistent across screens?",
     ["A reusable component with defined states", "A new layout for every button", "Random colours", "Different text sizes for every page"], 0),
    ("Contrast", "Which colour pairing generally gives body text high contrast?",
     ["Pale grey on white", "Yellow on white", "Dark navy on black", "Dark navy on white"], 3),
    ("Prototyping", "What is a wireframe mainly used to explore?",
     ["Server costs", "Layout and content structure", "Final photography", "Database indexes"], 1),
])

skill("research", "User research",
      "Interview three people about a recent task. Group the obstacles and test one proposed change.", [
    ("Interviews", "Which question invites a user to describe actual behaviour without leading them?",
     ["Was our design perfect?", "How did you book your last ticket?", "Would you love more buttons?", "Is blue better?"], 1),
    ("Usability testing", "How do you check whether users can find their order history?",
     ["Show them exactly where to click", "Count the colours", "Ask only the designer", "Give a task and observe without hints"], 3),
    ("Research synthesis", "What is a useful way to identify recurring issues in interview notes?",
     ["Delete negative feedback", "Count words only", "Group related observations into themes", "Keep only the first interview"], 2),
    ("Recruitment", "Who is most relevant for testing an app designed for first-year students?",
     ["A varied sample of first-year students", "Only the product team", "Only graduates", "Only designers"], 0),
])

skill("product", "Product planning",
      "Write a one-page brief with a user problem, a small first release and one measurable outcome.", [
    ("Requirements", "What makes an acceptance criterion useful?",
     ["It is vague", "It names the team", "It defines a testable outcome", "It lists every possible feature"], 2),
    ("Prioritisation", "Which two dimensions are often used to compare features for a small first release?",
     ["Title and font", "Impact and effort", "File type and size", "Team name and office"], 1),
    ("Success metrics", "Which measure best checks whether a simpler sign-up flow works?",
     ["Number of meetings", "Number of designs", "Number of employees", "Percentage of starters who finish sign-up"], 3),
    ("Scope", "What is the purpose of a minimum viable product?",
     ["Test a key assumption with a small usable release", "Ship all future features", "Skip user feedback", "Freeze all plans"], 0),
])

skill("hr", "Recruitment & onboarding",
      "Create a structured interview scorecard and a first-week onboarding checklist for a new intern.", [
    ("Job descriptions", "What helps applicants understand a role?",
     ["Clear responsibilities and relevant skills", "Only the company logo", "Unexplained abbreviations", "Only a job title"], 0),
    ("Structured interviews", "Which approach makes evaluations more consistent?",
     ["Different criteria per applicant", "Judging by first impression", "Shared job-related questions and a scoring rubric", "Only a casual conversation"], 2),
    ("Onboarding", "What helps a new hire get started on day one?",
     ["No introduction", "A first-week plan and a contact for questions", "An annual review", "No access to resources"], 1),
    ("Candidate privacy", "Who should have access to candidate documents?",
     ["Everyone online", "All other candidates", "Any visitor", "Only authorised staff involved in hiring"], 3),
])

skill("marketing", "Digital marketing",
      "Draft two versions of a campaign headline. Define the audience and compare click-through rates.", [
    ("Click-through rate", "A campaign gets 50 clicks from 1,000 impressions. What is the click-through rate?",
     ["0.5%", "50%", "20%", "5%"], 3),
    ("Search intent", "Which search has the clearest purchase intent?",
     ["History of running", "Buy running shoes size 8", "What is jogging?", "Benefits of running"], 1),
    ("A/B tests", "How can you isolate the effect of an email subject line?",
     ["Randomly split recipients and vary only the subject line", "Send two unrelated offers", "Change the audience and the price", "Vary every element"], 0),
    ("Conversion", "For a campaign to attract registrations, which action is a conversion?",
     ["An impression", "A page refresh", "A completed registration", "An email open"], 2),
])
