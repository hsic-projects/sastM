import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime, timedelta
import os

class ChickenFarmManager:
    def __init__(self, root):
        self.root = root
        self.root.title("🐔 نظام إدارة مزرعة دواجن")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize database
        self.setup_database()
        
        # Create main interface
        self.create_main_interface()
        
        # Load initial data
        self.load_dashboard_data()
    
    def setup_database(self):
        """Initialize SQLite database"""
        # Create data directory if it doesn't exist
        if not os.path.exists('data'):
            os.makedirs('data')
            
        self.conn = sqlite3.connect('data/farm.db')
        self.cursor = self.conn.cursor()
        
        # Create tables if they don't exist
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS flocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                start_date TEXT NOT NULL,
                initial_count INTEGER,
                current_count INTEGER,
                status TEXT DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Check if breed column exists, if not add it
        try:
            self.cursor.execute("SELECT breed FROM flocks LIMIT 1")
        except sqlite3.OperationalError:
            # السلالة column doesn't exist, so add it
            self.cursor.execute('ALTER TABLE flocks ADD COLUMN breed TEXT')
            print("Added breed column to flocks table")
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                flock_id INTEGER,
                record_date TEXT NOT NULL,
                mortality INTEGER DEFAULT 0,
                feed_consumption REAL,
                water_consumption REAL,
                average_weight REAL,
                notes TEXT,
                FOREIGN KEY (flock_id) REFERENCES flocks (id)
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                flock_id INTEGER,
                expense_date TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                FOREIGN KEY (flock_id) REFERENCES flocks (id)
            )
        ''')
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            flock_id INTEGER,
            record_date TEXT NOT NULL,
            mortality INTEGER DEFAULT 0,
            feed_consumption REAL,
            water_consumption REAL, 
            average_weight REAL,
            notes TEXT,
            FOREIGN KEY (flock_id) REFERENCES flocks (id)
            )
        ''')
    
        # ADD THIS CODE BLOCK - Check if water_consumption column exists
        try:
            self.cursor.execute("SELECT water_consumption FROM daily_records LIMIT 1")
        except sqlite3.OperationalError:
            # water_consumption column doesn't exist, so add it
            self.cursor.execute('ALTER TABLE daily_records ADD COLUMN water_consumption REAL')
            print("Added water_consumption column to daily_records table")
            
        self.conn.commit()
    
    def create_main_interface(self):
        """Create the main window with tabs"""
        
        # Header
        header_frame = tk.Frame(self.root, bg='#2E7D32', height=80)
        header_frame.pack(fill='x', padx=10, pady=10)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🐔 نظام إدارة مزرعة دواجن",
            font=('Arial', 20, 'bold'),
            fg='white',
            bg='#2E7D32'
        )
        title_label.pack(pady=20)
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_flocks_tab()
        self.create_daily_tab()
        self.create_expenses_tab()
        self.create_reports_tab()
        
        # الحالة bar
        self.status_bar = tk.Label(
            self.root,
            text="جاهز",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def create_dashboard_tab(self):
        """Create dashboard tab"""
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_tab, text="📊 لوحة التحكم")
        
        # Quick stats frame
        stats_frame = ttk.LabelFrame(self.dashboard_tab, text="بيان الحالة", padding=10)
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        # Stats widgets
        stats_grid = tk.Frame(stats_frame)
        stats_grid.pack(fill='x')
        
        # Total Flocks
        total_flocks_frame = tk.Frame(stats_grid, bg='#E3F2FD', relief=tk.RAISED, bd=1)
        total_flocks_frame.grid(row=0, column=0, padx=5, pady=5, sticky='ew')
        
        tk.Label(total_flocks_frame, text="أجمالى القطيع", font=('Arial', 12, 'bold'), 
                bg='#E3F2FD').pack(pady=(10, 0))
        self.total_flocks_label = tk.Label(total_flocks_frame, text="0", font=('Arial', 24, 'bold'), 
                                         bg='#E3F2FD', fg='#1976D2')
        self.total_flocks_label.pack(pady=(0, 10))
        
        # Active Flocks
        active_flocks_frame = tk.Frame(stats_grid, bg='#E8F5E8', relief=tk.RAISED, bd=1)
        active_flocks_frame.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        
        tk.Label(active_flocks_frame, text="القطعان النشطة", font=('Arial', 12, 'bold'), 
                bg='#E8F5E8').pack(pady=(10, 0))
        self.active_flocks_label = tk.Label(active_flocks_frame, text="0", font=('Arial', 24, 'bold'), 
                                          bg='#E8F5E8', fg='#2E7D32')
        self.active_flocks_label.pack(pady=(0, 10))
        
        # اليوم's وفيات
        mortality_frame = tk.Frame(stats_grid, bg='#FFEBEE', relief=tk.RAISED, bd=1)
        mortality_frame.grid(row=0, column=2, padx=5, pady=5, sticky='ew')
        
        tk.Label(mortality_frame, text="وفيات اليوم", font=('Arial', 12, 'bold'), 
                bg='#FFEBEE').pack(pady=(10, 0))
        self.mortality_label = tk.Label(mortality_frame, text="0", font=('Arial', 24, 'bold'), 
                                      bg='#FFEBEE', fg='#C62828')
        self.mortality_label.pack(pady=(0, 10))
        
        # أجمالى التكاليف
        expenses_frame = tk.Frame(stats_grid, bg='#FFF3E0', relief=tk.RAISED, bd=1)
        expenses_frame.grid(row=0, column=3, padx=5, pady=5, sticky='ew')
        
        tk.Label(expenses_frame, text="أجمالى التكاليف", font=('Arial', 12, 'bold'), 
                bg='#FFF3E0').pack(pady=(10, 0))
        self.expenses_label = tk.Label(expenses_frame, text="$0", font=('Arial', 24, 'bold'), 
                                     bg='#FFF3E0', fg='#EF6C00')
        self.expenses_label.pack(pady=(0, 10))
        
        # Configure grid weights
        for i in range(4):
            stats_grid.columnconfigure(i, weight=1)
        
        # Quick actions
        actions_frame = ttk.LabelFrame(self.dashboard_tab, text="عمليات سريعة", padding=10)
        actions_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(actions_frame, text="➕ إضافة قطيع جديد", command=self.add_new_flock,
                 bg='#4CAF50', fg='white', font=('Arial', 11)).pack(side=tk.LEFT, padx=5)
        tk.Button(actions_frame, text="📝 تسجيل البيانات اليومية", command=self.record_daily_data,
                 bg='#2196F3', fg='white', font=('Arial', 11)).pack(side=tk.LEFT, padx=5)
        tk.Button(actions_frame, text="💰 إضافة تكلفة", command=self.add_expense,
                 bg='#FF9800', fg='white', font=('Arial', 11)).pack(side=tk.LEFT, padx=5)
        
        # Recent activity
        activity_frame = ttk.LabelFrame(self.dashboard_tab, text="النشاط مؤخرا", padding=10)
        activity_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.activity_text = tk.Text(activity_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(activity_frame, orient="vertical", command=self.activity_text.yview)
        self.activity_text.configure(yscrollcommand=scrollbar.set)
        
        self.activity_text.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
    
    def create_flocks_tab(self):
        """Create flocks management tab"""
        self.flocks_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.flocks_tab, text="🐔 القطعان")
        
        # Controls frame
        controls_frame = tk.Frame(self.flocks_tab)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(controls_frame, text="➕ إضافة قطيع جديد", command=self.add_new_flock,
                 bg='#4CAF50', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(controls_frame, text="🔄 تحديث", command=self.load_flocks_data,
                 bg='#2196F3', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Flocks table
        table_frame = ttk.LabelFrame(self.flocks_tab, text="قائمة القطعان", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ('ترقيم', 'الأسم', 'تاريخ البداية', 'عدد البداية', 'العدد الحالى', 'الحالة')
        self.flocks_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        for col in columns:
            self.flocks_tree.heading(col, text=col)
            self.flocks_tree.column(col, width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.flocks_tree.yview)
        self.flocks_tree.configure(yscrollcommand=scrollbar.set)
        
        self.flocks_tree.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        
        # Load data
        self.load_flocks_data()
    
    def create_daily_tab(self):
        """Create daily records tab"""
        self.daily_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.daily_tab, text="📝 تقارير يومية")
        
        # Controls frame
        controls_frame = tk.Frame(self.daily_tab)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(controls_frame, text="➕ إضافة بيان يومى", command=self.record_daily_data,
                 bg='#4CAF50', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(controls_frame, text="🔄 تحديث", command=self.load_daily_records,
                 bg='#2196F3', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Daily records table
        table_frame = ttk.LabelFrame(self.daily_tab, text="تقارير يومية", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ('ترقيم', 'قطيع', 'تاريخ', 'وفيات', 'تغذية (كج)', 'مياة (لتر)', 'متوسط الأوزان', 'ملاحظات')
        self.daily_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        column_widths = {'ترقيم': 50, 'قطيع': 100, 'تاريخ': 100, 'وفيات': 80, 
                        'تغذية (كج)': 80, 'مياة (لتر)': 80, 'متوسط الأوزان': 90, 'ملاحظات': 150}
        
        for col in columns:
            self.daily_tree.heading(col, text=col)
            self.daily_tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.daily_tree.yview)
        self.daily_tree.configure(yscrollcommand=scrollbar.set)
        
        self.daily_tree.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        
        # Load data
        self.load_daily_records()
    
    def create_expenses_tab(self):
        """Create expenses tab"""
        self.expenses_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.expenses_tab, text="💰 التكاليف")
        
        # Controls frame
        controls_frame = tk.Frame(self.expenses_tab)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(controls_frame, text="➕ إضافة تكلفة", command=self.add_expense,
                 bg='#4CAF50', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(controls_frame, text="🔄 تحديث", command=self.load_expenses_data,
                 bg='#2196F3', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Summary frame
        summary_frame = ttk.LabelFrame(self.expenses_tab, text="ملخص التكلفة", padding=10)
        summary_frame.pack(fill='x', padx=10, pady=5)
        
        summary_text = tk.Frame(summary_frame)
        summary_text.pack(fill='x')
        
        self.total_expenses_label = tk.Label(summary_text, text="أجمالى التكاليف: $0.00", 
                                           font=('Arial', 12, 'bold'), fg='#C62828')
        self.total_expenses_label.pack(side=tk.LEFT)
        
        # التكاليف table
        table_frame = ttk.LabelFrame(self.expenses_tab, text="كل التكاليف", padding=10)
        table_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ('ترقيم', 'قطيع', 'تاريخ', 'الصنف', 'المبلغ', 'الوصف')
        self.expenses_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        # Define headings
        column_widths = {'ترقيم': 50, 'قطيع': 100, 'تاريخ': 100, 'الصنف': 100, 
                        'المبلغ': 100, 'الوصف': 200}
        
        for col in columns:
            self.expenses_tree.heading(col, text=col)
            self.expenses_tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.expenses_tree.yview)
        self.expenses_tree.configure(yscrollcommand=scrollbar.set)
        
        self.expenses_tree.pack(side=tk.LEFT, fill='both', expand=True)
        scrollbar.pack(side=tk.RIGHT, fill='y')
        
        # Load data
        self.load_expenses_data()
    
    def create_reports_tab(self):
        """Create reports tab"""
        self.reports_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.reports_tab, text="📊 التقارير")
        
        # Controls frame
        controls_frame = tk.Frame(self.reports_tab)
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        tk.Button(controls_frame, text="🔄 Generate Report", command=self.generate_report,
                 bg='#2196F3', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Report options frame
        options_frame = ttk.LabelFrame(self.reports_tab, text="Report Options", padding=10)
        options_frame.pack(fill='x', padx=10, pady=5)
        
        # قطيع selection
        tk.Label(options_frame, text="إختيار قطيع:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5)
        self.report_flock_var = tk.StringVar(value="كل القطعان")
        self.report_flock_combo = ttk.Combobox(options_frame, textvariable=self.report_flock_var, width=20)
        self.report_flock_combo.grid(row=0, column=1, sticky='w', pady=5, padx=(10, 0))
        
        # تاريخ range
        tk.Label(options_frame, text="تاريخ :", font=('Arial', 10)).grid(row=0, column=2, sticky='w', pady=5, padx=(20,0))
        
        # Start date
        self.start_date_var = tk.StringVar()
        start_entry = tk.Entry(options_frame, textvariable=self.start_date_var, width=12)
        start_entry.grid(row=0, column=3, sticky='w', pady=5, padx=(10, 0))
        start_entry.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        
        # End date
        tk.Label(options_frame, text="إلى", font=('Arial', 10)).grid(row=0, column=4, sticky='w', pady=5, padx=(5,0))
        self.end_date_var = tk.StringVar()
        end_entry = tk.Entry(options_frame, textvariable=self.end_date_var, width=12)
        end_entry.grid(row=0, column=5, sticky='w', pady=5, padx=(5, 0))
        end_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Report display area
        report_frame = ttk.LabelFrame(self.reports_tab, text="نتائج التقرير", padding=10)
        report_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Text widget for report
        self.report_text = tk.Text(report_frame, height=20, wrap=tk.WORD, font=('Arial', 10))
        report_scrollbar = ttk.Scrollbar(report_frame, orient="vertical", command=self.report_text.yview)
        self.report_text.configure(yscrollcommand=report_scrollbar.set)
        
        self.report_text.pack(side=tk.LEFT, fill='both', expand=True)
        report_scrollbar.pack(side=tk.RIGHT, fill='y')
        
        # Load flock options
        self.load_report_flocks()
    
    def generate_report(self):
        """Generate comprehensive report based on selected options"""
        try:
            # Clear previous report
            self.report_text.delete(1.0, tk.END)
            
            # Get report parameters
            selected_flock = self.report_flock_var.get()
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            
            # Validate dates
            try:
                datetime.strptime(start_date, '%Y-%m-%d')
                datetime.strptime(end_date, '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Please enter valid dates in YYYY-MM-DD format")
                return
            
            # Extract flock ترقيم if specific flock is selected
            flock_id = None
            if selected_flock != "كل القطعان":
                flock_id = int(selected_flock.split(" - ")[0])
            
            # Generate report header
            self.report_text.insert(tk.END, "🐔 CHICKEN FARM MANAGEMENT REPORT\n")
            self.report_text.insert(tk.END, "=" * 50 + "\n\n")
            
            self.report_text.insert(tk.END, f"Report Period: {start_date} إلى {end_date}\n")
            self.report_text.insert(tk.END, f"قطيع: {selected_flock}\n")
            self.report_text.insert(tk.END, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            
            # 1. قطيع Summary
            self.report_text.insert(tk.END, "1. FLOCK SUMMARY\n")
            self.report_text.insert(tk.END, "-" * 30 + "\n")
            
            if flock_id:
                # Specific flock report
                self.cursor.execute('''
                    SELECT name, start_date, initial_count, current_count, status 
                    FROM flocks WHERE id = ?
                ''', (flock_id,))
                flock = self.cursor.fetchone()
                
                if flock:
                    name, start_date_flock, initial, current, status = flock
                    mortality_rate = ((initial - current) / initial * 100) if initial > 0 else 0
                    
                    self.report_text.insert(tk.END, f"قطيع الأسم: {name}\n")
                    self.report_text.insert(tk.END, f"تاريخ البداية: {start_date_flock}\n")
                    self.report_text.insert(tk.END, f"عدد البداية : {initial}\n")
                    self.report_text.insert(tk.END, f"العدد الحالى : {current}\n")
                    self.report_text.insert(tk.END, f"وفيات Rate: {mortality_rate:.1f}%\n")
                    self.report_text.insert(tk.END, f"الحالة: {status}\n\n")
            else:
                # كل flocks summary
                self.cursor.execute('''
                    SELECT name, initial_count, current_count, status 
                    FROM flocks 
                    ORDER BY start_date DESC
                ''')
                flocks = self.cursor.fetchall()
                
                for flock in flocks:
                    name, initial, current, status = flock
                    mortality_rate = ((initial - current) / initial * 100) if initial > 0 else 0
                    self.report_text.insert(tk.END, f"{name}: {current}/{initial} birds ({mortality_rate:.1f}% loss) - {status}\n")
                self.report_text.insert(tk.END, "\n")
            
            # 2. تقارير يومية Summary
            self.report_text.insert(tk.END, "2. DAILY RECORDS SUMMARY\n")
            self.report_text.insert(tk.END, "-" * 30 + "\n")
            
            # Build query for daily records
            daily_query = '''
                SELECT f.name, SUM(dr.mortality), SUM(dr.feed_consumption), 
                       AVG(dr.average_weight), COUNT(dr.id)
                FROM daily_records dr
                JOIN flocks f ON dr.flock_id = f.id
                WHERE dr.record_date BETWEEN ? AND ?
            '''
            daily_params = [start_date, end_date]
            
            if flock_id:
                daily_query += " AND dr.flock_id = ?"
                daily_params.append(flock_id)
            
            daily_query += " GROUP BY f.name ORDER BY f.name"
            
            self.cursor.execute(daily_query, daily_params)
            daily_stats = self.cursor.fetchall()
            
            if daily_stats:
                for stat in daily_stats:
                    name, total_mortality, total_feed, avg_weight, record_count = stat
                    self.report_text.insert(tk.END, f"{name}:\n")
                    self.report_text.insert(tk.END, f"  • Total وفيات: {total_mortality or 0} birds\n")
                    self.report_text.insert(tk.END, f"  • Total Feed: {total_feed or 0:.1f} kg\n")
                    self.report_text.insert(tk.END, f"  • متوسط الأوزان: {avg_weight or 0:.2f} kg\n")
                    self.report_text.insert(tk.END, f"  • Records: {record_count} days\n")
            else:
                self.report_text.insert(tk.END, "No daily records found for the selected period.\n")
            self.report_text.insert(tk.END, "\n")
            
            # 3. التكاليف Summary
            self.report_text.insert(tk.END, "3. EXPENSES SUMMARY\n")
            self.report_text.insert(tk.END, "-" * 30 + "\n")
            
            # Build query for expenses
            expense_query = '''
                SELECT category, SUM(amount), COUNT(*)
                FROM expenses
                WHERE expense_date BETWEEN ? AND ?
            '''
            expense_params = [start_date, end_date]
            
            if flock_id:
                expense_query += " AND flock_id = ?"
                expense_params.append(flock_id)
            
            expense_query += " GROUP BY category ORDER BY SUM(amount) DESC"
            
            self.cursor.execute(expense_query, expense_params)
            expense_stats = self.cursor.fetchall()
            
            total_expenses = 0
            if expense_stats:
                for stat in expense_stats:
                    category, amount, count = stat
                    total_expenses += amount
                    self.report_text.insert(tk.END, f"{category}: ${amount:.2f} ({count} records)\n")
                
                self.report_text.insert(tk.END, f"\nTotal التكاليف: ${total_expenses:.2f}\n")
                
                # Calculate cost per bird if we have flock data
                if flock_id:
                    self.cursor.execute('SELECT current_count FROM flocks WHERE id = ?', (flock_id,))
                    current_count = self.cursor.fetchone()[0]
                    if current_count > 0:
                        cost_per_bird = total_expenses / current_count
                        self.report_text.insert(tk.END, f"Cost per Bird: ${cost_per_bird:.2f}\n")
            else:
                self.report_text.insert(tk.END, "No expenses found for the selected period.\n")
            self.report_text.insert(tk.END, "\n")
            
            # 4. Performance Metrics
            self.report_text.insert(tk.END, "4. PERFORMANCE METRICS\n")
            self.report_text.insert(tk.END, "-" * 30 + "\n")
            
            if daily_stats and total_expenses > 0:
                total_feed = sum(stat[2] or 0 for stat in daily_stats)
                total_mortality = sum(stat[1] or 0 for stat in daily_stats)
                total_birds_start = sum(stat[1] for stat in flocks) if not flock_id else initial
                
                if total_feed > 0 and total_birds_start > 0:
                    avg_feed_per_bird = total_feed / total_birds_start
                    self.report_text.insert(tk.END, f"Average Feed per Bird: {avg_feed_per_bird:.2f} kg\n")
                
                if total_mortality > 0:
                    self.report_text.insert(tk.END, f"Total وفيات: {total_mortality} birds\n")
            
            self.report_text.insert(tk.END, "\n" + "=" * 50 + "\n")
            self.report_text.insert(tk.END, "END OF REPORT\n")
            
            # Scroll to top
            self.report_text.see(1.0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed إلى generate report: {str(e)}")
    
    def load_dashboard_data(self):
        """Load data for dashboard"""
        try:
            # Total flocks
            self.cursor.execute("SELECT COUNT(*) FROM flocks")
            total_flocks = self.cursor.fetchone()[0]
            self.total_flocks_label.config(text=str(total_flocks))
            
            # Active flocks
            self.cursor.execute("SELECT COUNT(*) FROM flocks WHERE status = 'active'")
            active_flocks = self.cursor.fetchone()[0]
            self.active_flocks_label.config(text=str(active_flocks))
            
            # اليوم's mortality
            today = datetime.now().strftime('%Y-%m-%d')
            self.cursor.execute("SELECT SUM(mortality) FROM daily_records WHERE record_date = ?", (today,))
            mortality = self.cursor.fetchone()[0] or 0
            self.mortality_label.config(text=str(mortality))
            
            # Total expenses
            self.cursor.execute("SELECT SUM(amount) FROM expenses")
            expenses = self.cursor.fetchone()[0] or 0
            self.expenses_label.config(text=f"${expenses:,.2f}")
            
            # Recent activity
            self.load_recent_activity()
            
        except Exception as e:
            self.show_error(f"Error loading dashboard data: {str(e)}")
    
    def load_flocks_data(self):
        """Load flocks data into treeview"""
        try:
            # Clear existing data
            for item in self.flocks_tree.get_children():
                self.flocks_tree.delete(item)
            
            # Fetch flocks data
            self.cursor.execute('''
                SELECT id, name, start_date, initial_count, current_count, status 
                FROM flocks 
                ORDER BY start_date DESC
            ''')
            
            flocks = self.cursor.fetchall()
            
            # Insert data into treeview
            for flock in flocks:
                self.flocks_tree.insert('', 'end', values=flock)
                
        except Exception as e:
            self.show_error(f"Error loading flocks data: {str(e)}")
    
    def load_daily_records(self):
        """Load daily records into treeview"""
        try:
            # Clear existing data
            for item in self.daily_tree.get_children():
                self.daily_tree.delete(item)
            
            # Fetch daily records with flock names
            self.cursor.execute('''
                SELECT dr.id, f.name, dr.record_date, dr.mortality, dr.feed_consumption, 
                       dr.water_consumption, dr.average_weight, dr.notes
                FROM daily_records dr
                JOIN flocks f ON dr.flock_id = f.id
                ORDER BY dr.record_date DESC, dr.id DESC
            ''')
            
            records = self.cursor.fetchall()
            
            # Insert data into treeview
            for record in records:
                # Format the data for display
                formatted_record = (
                    record[0],  # ترقيم
                    record[1],  # قطيع name
                    record[2],  # تاريخ
                    record[3],  # وفيات
                    f"{record[4] or 0:.1f}",  # Feed
                    f"{record[5] or 0:.1f}",  # Water
                    f"{record[6] or 0:.2f}" if record[6] else "N/A",  # متوسط الأوزان
                    record[7] or ""  # ملاحظات
                )
                self.daily_tree.insert('', 'end', values=formatted_record)
                
        except Exception as e:
            self.show_error(f"Error loading daily records: {str(e)}")
    
    def load_expenses_data(self):
        """Load expenses data into treeview"""
        try:
            # Clear existing data
            for item in self.expenses_tree.get_children():
                self.expenses_tree.delete(item)
            
            # Fetch expenses with flock names
            self.cursor.execute('''
                SELECT e.id, f.name, e.expense_date, e.category, e.amount, e.description
                FROM expenses e
                JOIN flocks f ON e.flock_id = f.id
                ORDER BY e.expense_date DESC, e.id DESC
            ''')
            
            expenses = self.cursor.fetchall()
            
            # Insert data into treeview
            for expense in expenses:
                formatted_expense = (
                    expense[0],  # ترقيم
                    expense[1],  # قطيع name
                    expense[2],  # تاريخ
                    expense[3],  # الصنف
                    f"${expense[4]:.2f}",  # المبلغ
                    expense[5] or ""  # الوصف
                )
                self.expenses_tree.insert('', 'end', values=formatted_expense)
            
            # Update total expenses
            self.cursor.execute("SELECT SUM(amount) FROM expenses")
            total = self.cursor.fetchone()[0] or 0
            self.total_expenses_label.config(text=f"أجمالى التكاليف: ${total:,.2f}")
                
        except Exception as e:
            self.show_error(f"Error loading expenses data: {str(e)}")
    
    def load_recent_activity(self):
        """Load recent activity into dashboard"""
        try:
            self.activity_text.delete(1.0, tk.END)
            
            # Get recent daily records
            self.cursor.execute('''
                SELECT f.name, dr.record_date, dr.mortality, dr.feed_consumption
                FROM daily_records dr
                JOIN flocks f ON dr.flock_id = f.id
                ORDER BY dr.record_date DESC, dr.id DESC
                LIMIT 10
            ''')
            
            records = self.cursor.fetchall()
            
            for record in records:
                flock_name, date, mortality, feed = record
                self.activity_text.insert(tk.END, 
                    f"• {date} - {flock_name}: {mortality} mortality, {feed}kg feed\n")
            
            # Get recent expenses
            self.cursor.execute('''
                SELECT f.name, e.expense_date, e.amount, e.category
                FROM expenses e
                JOIN flocks f ON e.flock_id = f.id
                ORDER BY e.expense_date DESC, e.id DESC
                LIMIT 5
            ''')
            
            expenses = self.cursor.fetchall()
            
            for expense in expenses:
                flock_name, date, amount, category = expense
                self.activity_text.insert(tk.END, 
                    f"• {date} - {flock_name}: ${amount:.2f} for {category}\n")
            
        except Exception as e:
            self.activity_text.insert(tk.END, f"Error loading activity: {str(e)}")
    
    def load_report_flocks(self):
        """Load flock options for reports"""
        try:
            self.cursor.execute("SELECT id, name FROM flocks WHERE status = 'active'")
            flocks = self.cursor.fetchall()
            
            flock_options = ["كل القطعان"]
            for flock in flocks:
                flock_options.append(f"{flock[0]} - {flock[1]}")
            
            self.report_flock_combo['values'] = flock_options
            
        except Exception as e:
            self.show_error(f"Error loading flock options: {str(e)}")
    
    def add_new_flock(self):
        """Open dialog to add new flock"""
        # Create a new top-level window
        add_window = tk.Toplevel(self.root)
        add_window.title("إضافة قطيع جديد")
        add_window.geometry("400x300")
        add_window.configure(bg='#f0f0f0')
        add_window.transient(self.root)
        add_window.grab_set()
        
        # Center the window
        add_window.update_idletasks()
        x = (add_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (add_window.winfo_screenheight() // 2) - (300 // 2)
        add_window.geometry(f'400x300+{x}+{y}')
        
        # Main frame
        main_frame = tk.Frame(add_window, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="إضافة قطيع جديد", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=(0, 20))
        
        # Form frame
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(fill='x')
        
        # قطيع الأسم
        tk.Label(form_frame, text="قطيع الأسم:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=5)
        name_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        name_entry.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # السلالة (Optional)
        tk.Label(form_frame, text="السلالة:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=5)
        breed_combobox = ttk.Combobox(form_frame, width=27, font=('Arial', 10),
                                     values=["دجاج لاحم", "بياض", "بط", "وز", "أخرى"])
        breed_combobox.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        breed_combobox.set("دجاج لاحم")
        
        # تاريخ البداية
        tk.Label(form_frame, text="تاريخ البداية:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=5)
        date_frame = tk.Frame(form_frame, bg='#f0f0f0')
        date_frame.grid(row=2, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        today = datetime.now().strftime('%Y-%m-%d')
        date_entry = tk.Entry(date_frame, width=15, font=('Arial', 10))
        date_entry.pack(side=tk.LEFT)
        date_entry.insert(0, today)
        
        tk.Button(date_frame, text="اليوم", command=lambda: date_entry.delete(0, tk.END) or date_entry.insert(0, today),
                 bg='#E0E0E0', font=('Arial', 8)).pack(side=tk.LEFT, padx=(5, 0))
        
        # عدد البداية 
        tk.Label(form_frame, text="عدد البداية :*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', pady=5)
        count_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        count_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(10, 0))
        count_entry.insert(0, "100")
        
        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill='x', pady=(20, 0))
        
        def save_flock():
            """حفظ the new flock to database"""
            try:
                name = name_entry.get().strip()
                breed = breed_combobox.get().strip()
                start_date = date_entry.get().strip()
                initial_count = count_entry.get().strip()
                
                if not name:
                    messagebox.showerror("Error", "Please enter a flock name")
                    return
                
                if not start_date:
                    messagebox.showerror("Error", "Please enter a start date")
                    return
                
                try:
                    initial_count = int(initial_count)
                    if initial_count <= 0:
                        messagebox.showerror("Error", "عدد البداية count must be greater than 0")
                        return
                except ValueError:
                    messagebox.showerror("Error", "عدد البداية count must be a valid number")
                    return
                
                # Insert into database
                try:
                    self.cursor.execute('''
                        INSERT INTO flocks (name, breed, start_date, initial_count, current_count)
                        VALUES (?, ?, ?, ?, ?)
                    ''', (name, breed, start_date, initial_count, initial_count))
                except sqlite3.OperationalError:
                    self.cursor.execute('''
                        INSERT INTO flocks (name, start_date, initial_count, current_count)
                        VALUES (?, ?, ?, ?)
                    ''', (name, start_date, initial_count, initial_count))
                
                self.conn.commit()
                
                messagebox.showinfo("Success", f"قطيع '{name}' added successfully!")
                self.load_dashboard_data()
                self.load_flocks_data()
                self.load_report_flocks()
                add_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed إلى add flock: {str(e)}")
        
        def cancel():
            add_window.destroy()
        
        tk.Button(button_frame, text="حفظ قطيع", command=save_flock,
                 bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                 width=12).pack(side=tk.RIGHT, padx=(10, 0))
        tk.Button(button_frame, text="إلغاء", command=cancel,
                 bg='#f44336', fg='white', font=('Arial', 10),
                 width=10).pack(side=tk.RIGHT)
        
        name_entry.focus()
    
    def record_daily_data(self):
        """Open dialog to record daily data"""
        # Check if there are active flocks
        self.cursor.execute("SELECT COUNT(*) FROM flocks WHERE status = 'active'")
        if self.cursor.fetchone()[0] == 0:
            messagebox.showwarning("Warning", "No active flocks found. Please add a flock first.")
            return
        
        # Create a new top-level window
        daily_window = tk.Toplevel(self.root)
        daily_window.title("تسجيل البيانات اليومية")
        daily_window.geometry("500x400")
        daily_window.configure(bg='#f0f0f0')
        daily_window.transient(self.root)
        daily_window.grab_set()
        
        # Center the window
        daily_window.update_idletasks()
        x = (daily_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (daily_window.winfo_screenheight() // 2) - (400 // 2)
        daily_window.geometry(f'500x400+{x}+{y}')
        
        # Main frame
        main_frame = tk.Frame(daily_window, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="تسجيل البيانات اليومية", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=(0, 20))
        
        # Form frame
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(fill='x')
        
        # قطيع selection
        tk.Label(form_frame, text="إختيار قطيع:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=5)
        
        self.cursor.execute("SELECT id, name FROM flocks WHERE status = 'active'")
        flocks = self.cursor.fetchall()
        flock_options = [f"{flock[0]} - {flock[1]}" for flock in flocks]
        
        flock_combo = ttk.Combobox(form_frame, values=flock_options, width=30, font=('Arial', 10))
        flock_combo.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        if flock_options:
            flock_combo.set(flock_options[0])
        
        # تاريخ
        tk.Label(form_frame, text="تاريخ:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=5)
        
        date_frame = tk.Frame(form_frame, bg='#f0f0f0')
        date_frame.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        today = datetime.now().strftime('%Y-%m-%d')
        date_entry = tk.Entry(date_frame, width=15, font=('Arial', 10))
        date_entry.pack(side=tk.LEFT)
        date_entry.insert(0, today)
        
        tk.Button(date_frame, text="اليوم", command=lambda: date_entry.delete(0, tk.END) or date_entry.insert(0, today),
                 bg='#E0E0E0', font=('Arial', 8)).pack(side=tk.LEFT, padx=(5, 0))
        
        # وفيات
        tk.Label(form_frame, text="وفيات:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=5)
        mortality_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        mortality_entry.grid(row=2, column=1, sticky='ew', pady=5, padx=(10, 0))
        mortality_entry.insert(0, "0")
        
        # Feed Consumption
        tk.Label(form_frame, text="تغذية (كج):", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', pady=5)
        feed_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        feed_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(10, 0))
        feed_entry.insert(0, "0")
        
        # Water Consumption
        tk.Label(form_frame, text="مياة (لتر):", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky='w', pady=5)
        water_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        water_entry.grid(row=4, column=1, sticky='ew', pady=5, padx=(10, 0))
        water_entry.insert(0, "0")
        
        # Average Weight
        tk.Label(form_frame, text="متوسط الأوزان (kg):", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='w', pady=5)
        weight_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        weight_entry.grid(row=5, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # ملاحظات
        tk.Label(form_frame, text="ملاحظات:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky='w', pady=5)
        notes_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        notes_entry.grid(row=6, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill='x', pady=(20, 0))
        
        def save_daily_record():
            """حفظ the daily record to database"""
            try:
                # Get values from form
                flock_selection = flock_combo.get()
                date = date_entry.get().strip()
                mortality = mortality_entry.get().strip()
                feed = feed_entry.get().strip()
                water = water_entry.get().strip()
                weight = weight_entry.get().strip()
                notes = notes_entry.get().strip()
                
                # Validation
                if not flock_selection:
                    messagebox.showerror("Error", "Please select a flock")
                    return
                
                if not date:
                    messagebox.showerror("Error", "Please enter a date")
                    return
                
                # Extract flock ترقيم
                flock_id = int(flock_selection.split(" - ")[0])
                
                # Convert numeric values
                try:
                    mortality = int(mortality) if mortality else 0
                    feed = float(feed) if feed else 0
                    water = float(water) if water else 0
                    weight = float(weight) if weight else None
                except ValueError:
                    messagebox.showerror("Error", "Please enter valid numbers for mortality, feed, water, and weight")
                    return
                
                # Insert into database
                self.cursor.execute('''
                    INSERT INTO daily_records (flock_id, record_date, mortality, feed_consumption, 
                                             water_consumption, average_weight, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (flock_id, date, mortality, feed, water, weight, notes))
                
                # Update flock current count
                self.cursor.execute('SELECT current_count FROM flocks WHERE id = ?', (flock_id,))
                current_count = self.cursor.fetchone()[0]
                new_count = current_count - mortality
                self.cursor.execute('UPDATE flocks SET current_count = ? WHERE id = ?', (new_count, flock_id))
                
                self.conn.commit()
                
                messagebox.showinfo("Success", "Daily record added successfully!")
                self.load_dashboard_data()
                self.load_daily_records()
                daily_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add daily record: {str(e)}")
        
        def cancel():
            daily_window.destroy()
        
        tk.Button(button_frame, text="حفظ Record", command=save_daily_record,
                 bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                 width=12).pack(side=tk.RIGHT, padx=(10, 0))
        tk.Button(button_frame, text="إلغاء", command=cancel,
                 bg='#f44336', fg='white', font=('Arial', 10),
                 width=10).pack(side=tk.RIGHT)
        
        flock_combo.focus()
    
    def add_expense(self):
        """Open dialog to add expense"""
        # Check if there are active flocks
        self.cursor.execute("SELECT COUNT(*) FROM flocks WHERE status = 'active'")
        if self.cursor.fetchone()[0] == 0:
            messagebox.showwarning("Warning", "No active flocks found. Please add a flock first.")
            return
        
        # Create a new top-level window
        expense_window = tk.Toplevel(self.root)
        expense_window.title("إضافة تكلفة")
        expense_window.geometry("500x350")
        expense_window.configure(bg='#f0f0f0')
        expense_window.transient(self.root)
        expense_window.grab_set()
        
        # Center the window
        expense_window.update_idletasks()
        x = (expense_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (expense_window.winfo_screenheight() // 2) - (350 // 2)
        expense_window.geometry(f'500x350+{x}+{y}')
        
        # Main frame
        main_frame = tk.Frame(expense_window, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = tk.Label(main_frame, text="إضافة تكلفة", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=(0, 20))
        
        # Form frame
        form_frame = tk.Frame(main_frame, bg='#f0f0f0')
        form_frame.pack(fill='x')
        
        # قطيع selection
        tk.Label(form_frame, text="إختيار قطيع:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=5)
        
        self.cursor.execute("SELECT id, name FROM flocks WHERE status = 'active'")
        flocks = self.cursor.fetchall()
        flock_options = [f"{flock[0]} - {flock[1]}" for flock in flocks]
        
        flock_combo = ttk.Combobox(form_frame, values=flock_options, width=30, font=('Arial', 10))
        flock_combo.grid(row=0, column=1, sticky='ew', pady=5, padx=(10, 0))
        if flock_options:
            flock_combo.set(flock_options[0])
        
        # تاريخ
        tk.Label(form_frame, text="تاريخ:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=5)
        
        date_frame = tk.Frame(form_frame, bg='#f0f0f0')
        date_frame.grid(row=1, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        today = datetime.now().strftime('%Y-%m-%d')
        date_entry = tk.Entry(date_frame, width=15, font=('Arial', 10))
        date_entry.pack(side=tk.LEFT)
        date_entry.insert(0, today)
        
        tk.Button(date_frame, text="اليوم", command=lambda: date_entry.delete(0, tk.END) or date_entry.insert(0, today),
                 bg='#E0E0E0', font=('Arial', 8)).pack(side=tk.LEFT, padx=(5, 0))
        
        # الصنف
        tk.Label(form_frame, text="الصنف:*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=5)
        category_combo = ttk.Combobox(form_frame, width=27, font=('Arial', 10),
                                     values=["Feed", "Medicine", "Equipment", "Labor", "Utilities", "Other"])
        category_combo.grid(row=2, column=1, sticky='ew', pady=5, padx=(10, 0))
        category_combo.set("Feed")
        
        # المبلغ
        tk.Label(form_frame, text="المبلغ ($):*", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', pady=5)
        amount_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        amount_entry.grid(row=3, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # الوصف
        tk.Label(form_frame, text="الوصف:", bg='#f0f0f0', 
                font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky='w', pady=5)
        desc_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        desc_entry.grid(row=4, column=1, sticky='ew', pady=5, padx=(10, 0))
        
        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)
        
        # Button frame
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill='x', pady=(20, 0))
        
        def save_expense():
            """حفظ the expense to database"""
            try:
                # Get values from form
                flock_selection = flock_combo.get()
                date = date_entry.get().strip()
                category = category_combo.get().strip()
                amount = amount_entry.get().strip()
                description = desc_entry.get().strip()
                
                # Validation
                if not flock_selection:
                    messagebox.showerror("Error", "Please select a flock")
                    return
                
                if not date:
                    messagebox.showerror("Error", "Please enter a date")
                    return
                
                if not category:
                    messagebox.showerror("Error", "Please select a category")
                    return
                
                if not amount:
                    messagebox.showerror("Error", "Please enter an amount")
                    return
                
                # Extract flock ترقيم and convert amount
                flock_id = int(flock_selection.split(" - ")[0])
                
                try:
                    amount = float(amount)
                    if amount <= 0:
                        messagebox.showerror("Error", "المبلغ must be greater than 0")
                        return
                except ValueError:
                    messagebox.showerror("Error", "Please enter a valid amount")
                    return
                
                # Insert into database
                self.cursor.execute('''
                    INSERT INTO expenses (flock_id, expense_date, category, amount, description)
                    VALUES (?, ?, ?, ?, ?)
                ''', (flock_id, date, category, amount, description))
                
                self.conn.commit()
                
                messagebox.showinfo("Success", "Expense added successfully!")
                self.load_dashboard_data()
                self.load_expenses_data()
                expense_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add expense: {str(e)}")
        
        def cancel():
            expense_window.destroy()
        
        tk.Button(button_frame, text="حفظ Expense", command=save_expense,
                 bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                 width=12).pack(side=tk.RIGHT, padx=(10, 0))
        tk.Button(button_frame, text="إلغاء", command=cancel,
                 bg='#f44336', fg='white', font=('Arial', 10),
                 width=10).pack(side=tk.RIGHT)
        
        category_combo.focus()
    
    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
    
    def __del__(self):
        """Close database connection when object is destroyed"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = ChickenFarmManager(root)
    root.mainloop()

if __name__ == "__main__":
    main()