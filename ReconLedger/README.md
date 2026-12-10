
\# ReconLedger\
\### Financial Transaction Reconciliation & Exception Management System\
\
ReconLedger is a Flask-based financial reconciliation application designed to import transaction data from multiple financial sources, identify matching transactions, detect duplicates, and highlight unmatched records.\
\
It uses Python, Flask, PostgreSQL, HTML5 and CSS3 to provide a centralized transaction reconciliation workflow.\
\
\---\
\
\## 1. Project Overview\
\
Financial institutions and businesses receive transaction records from different sources. Comparing these records manually can be time-consuming and may lead to errors.\
\
ReconLedger helps simplify this process through:\
\
\- Multi-source transaction imports.\
\- Automated transaction matching.\
\- Duplicate transaction detection.\
\- Unmatched transaction identification.\
\- Reconciliation history.\
\- Import history and reporting.\
\
\## 2. Technology Stack\
\
\| Technology | Purpose |\
\|---|---|\
\| Python | Backend programming |\
\| Flask | Web application framework |\
\| PostgreSQL | Relational database |\
\| HTML5 | Page structure |\
\| CSS3 | User interface styling |\
\| Pandas | CSV and Excel processing |\
\| Werkzeug | Password hashing |\
\| psycopg2 | PostgreSQL connectivity |\
\
\## 3. Main Features\
\
\### Authentication\
\- Administrator login.\
\- Session-based authentication.\
\- Secure password hashing.\
\
\### Transaction Management\
\- Import CSV files.\
\- Import Excel files.\
\- Transaction validation.\
\- Transaction history.\
\- Multiple financial data sources.\
\
\### Reconciliation\
\- Select internal and external sources.\
\- Match transactions using transaction references.\
\- Match transactions using date, amount and currency.\
\- Generate reconciliation results.\
\- Store reconciliation history.\
\
\### Duplicate Detection\
\- Identify duplicate transaction records.\
\- Display duplicate transaction information.\
\
\### Exception Management\
\- Identify missing external transactions.\
\- Identify missing internal transactions.\
\- Display unmatched records.\
\
\### Reports and Audit\
\- Transaction reports.\
\- Reconciliation results.\
\- Audit activity logging.\
\
\## 4. Bank Demo Data\
\
ReconLedger includes fictional bank transaction datasets for testing the import and reconciliation features.\
\
The following CSV files are provided:\
\
\| Bank | File |\
\|---|---|\
\| Test Bank | Test_Bank_transactions.csv |\
\| HDFC Bank | HDFC_Bank_transactions.csv |\
\| ICICI Bank | ICICI_Bank_transactions.csv |\
\| SBI Bank | SBI_Bank_transactions.csv |\
\| Axis Bank | Axis_Bank_transactions.csv |\
\
\### Dataset Structure\
\
Each CSV file contains these columns:\
\
\| Column | Description |\
\|---|---|\
\| source_transaction_id | Unique transaction reference |\
\| transaction_date | Transaction date |\
\| amount | Transaction amount |\
\| currency | Currency code |\
\| description | Transaction description |\
\
\### Demo Dataset Details\
\
\- Shared transaction references: TXN1001–TXN1008.\
\- Different bank-specific transaction references.\
\- INR currency.\
\- Fictional transaction descriptions.\
\- Matching and unmatched transaction examples.\
\
\*\*Important:\*\* These datasets are synthetic demonstration data. They are not actual bank statements and are not connected to real banking services.\
\
\## 5. How to Test Bank Reconciliation\
\
1\. Create the required bank sources in ReconLedger.\
2\. Open the Transactions Import section.\
3\. Select Test Bank.\
4\. Upload \`Test_Bank_transactions.csv\`.\
5\. Import the transactions.\
6\. Repeat the process for HDFC Bank using \`HDFC_Bank_transactions.csv\`.\
7\. Open the Reconciliation section.\
8\. Select Test Bank as Internal source.\
9\. Select HDFC Bank as External source.\
10\. Run reconciliation.\
11\. View matched and unmatched transaction records.\
\
The shared transaction references demonstrate successful matching, while bank-specific transactions demonstrate exception handling.\
\
\## 6. Project Structure\
\
\`\`\`text\
ReconLedger/\
│\
├── app.py\
├── config.py\
├── create_admin.py\
├── requirements.txt\
├── README.md\
├── .env.example\
├── .gitignore\
│\
├── database/\
│   └── connection.py\
│\
├── modules/\
│   ├── authentication/\
│   ├── transactions/\
│   ├── reconciliation/\
│   ├── analytics/\
│   ├── reports/\
│   ├── audit/\
│   └── exceptions/\
│\
├── templates/\
├── static/\
├── tests/\
│\
├── uploads/\
├── exports/\
└── logs/\
\`\`\`\
\
\## 7. Installation and Setup\
\
\### Requirements\
\
\- Python 3.10 or later.\
\- PostgreSQL.\
\- Visual Studio Code.\
\- Git.\
\
\### Step 1: Clone Repository\
\
\`\`\`bash\
git clone YOUR_GITHUB_REPOSITORY_URL\
cd ReconLedger\
\`\`\`\
\
\### Step 2: Create Virtual Environment\
\
\`\`\`bash\
python -m venv .venv\
\`\`\`\
\
Activate on Windows PowerShell:\
\
\`\`\`powershell\
.\\.venv\Scripts\Activate.ps1\
\`\`\`\
\
\### Step 3: Install Dependencies\
\
\`\`\`bash\
python -m pip install --upgrade pip\
pip install -r requirements.txt\
\`\`\`\
\
\### Step 4: Configure Environment\
\
Copy the example configuration:\
\
\`\`\`powershell\
Copy-Item .env.example .env\
\`\`\`\
\
Update \`.env\` with your local PostgreSQL credentials:\
\
\`\`\`env\
APP_ENV=development\
SECRET_KEY=your-secret-key\
DB_HOST=localhost\
DB_PORT=5432\
DB_NAME=reconledger_db\
DB_USER=postgres\
DB_PASSWORD=your-postgresql-password\
MAX_CONTENT_LENGTH=10485760\
\`\`\`\
\
\### Step 5: Create PostgreSQL Database\
\
In pgAdmin Query Tool, execute:\
\
\`\`\`sql\
CREATE DATABASE reconledger_db;\
\`\`\`\
\
Initialize the required application tables using the project's database schema/setup scripts.\
\
\### Step 6: Create Administrator\
\
\`\`\`bash\
python create_admin.py\
\`\`\`\
\
Enter your administrator name, email and password when prompted.\
\
\### Step 7: Start Application\
\
\`\`\`bash\
python app.py\
\`\`\`\
\
Open the application:\
\
\`\`\`text\
http\://127.0.0.1:5000/\
\`\`\`\
\
\## 8. Database\
\
ReconLedger uses PostgreSQL to store application and transaction information.\
\
Main database tables include:\
\
\- app_users\
\- data_sources\
\- import_batches\
\- transactions\
\- reconciliation_runs\
\- reconciliation_matches\
\- exceptions\
\
The database supports relationships between financial sources, imported batches, transactions and reconciliation records.\
\
\## 9. Security\
\
\- Environment-based configuration.\
\- Password hashing using Werkzeug.\
\- Session-based authentication.\
\- Parameterized SQL queries.\
\- Database connection management.\
\- Sensitive configuration excluded from Git.\
\
Never upload \`.env\`, passwords, database backups or real financial records to a public repository.\
\
\## 10. Future Enhancements\
\
\- Automated scheduled reconciliation.\
\- Advanced transaction matching algorithms.\
\- More detailed analytics dashboards.\
\- PDF and Excel report generation.\
\- Additional financial data source integrations.\
\- Improved exception resolution workflows.\
\
\## 11. Project Purpose\
\
ReconLedger was developed as a practical database management and Python web development project to demonstrate financial transaction processing, relational database management, automated reconciliation and exception detection.\
\
\---\
\
\*\*Project Name:\*\* ReconLedger  \
\*\*Backend:\*\* Python / Flask  \
\*\*Database:\*\* PostgreSQL  \
\*\*Interface:\*\* HTML5 / CSS3  \
\*\*Dataset:\*\* Synthetic bank transaction CSV files\
\
\*\*Note:\*\* ReconLedger is an educational demonstration project and does not provide direct access to banking systems or real financial accounts.\
\