# Zippto Night Owl

# Findings
- Night orders lose ₹21.52 each since launch; day orders earn ₹97.17.
- The free-delivery lift in night orders fell from +37% in week 1 to 0% in week 8.
- Free delivery lowered total contribution per user by ₹7.47 over 8 weeks.

# Recommendation
End free night delivery, keep nights in Bengaluru and Mumbai, and test 2 night stores instead of 4 in Gurugram and Hyderabad.

# Data cleaning
340,249 raw rows → 3,702 duplicates and 900 test rows removed → 316,981 delivered orders (plus 10,005 refund and 8,661 cancelled rows). UTC timestamps are converted to IST, city spellings are standardised, and refunds take night/day from their parent order.

# Repository
| Path | What it does |
| `sql/01_clean.sql` | Cleaning and margin build-up |
| `sql/02_questions.sql` | The 12 business questions |
| `run.py` | Runs the SQL and writes the answers |
| `analysis.py` | Experiment, scenarios and forecast |
| `check.py` | Recomputes the 12 answers in pandas |
| `build_docs.py` | Builds the report and memo PDFs |
| `app.py` | Streamlit dashboard |

# Run locally
```bash
pip install -r requirements.txt -r requirements-analysis.txt reportlab
python run.py
python analysis.py
python check.py
streamlit run app.py
```
To rebuild the PDFs, run `python build_docs.py` (uses the Linux DejaVu font path).

# Limits
Margin follows the cost sheet and excludes refunds (night is −₹34.44 with them). The experiment covers only 8 weeks, and the city recommendation rests on scenario estimates. AI use is described in the report.
