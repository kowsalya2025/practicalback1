import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json
import os
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
import sqlite3

class BillingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Billing & Invoice Management System")
        self.root.geometry("1400x800")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize database
        self.init_database()
        
        # Variables
        self.items = []
        self.invoice_number = self.generate_invoice_number()
        
        # Company Details (Editable via Settings)
        self.company_info = self.load_company_info()
        
        # Create UI
        self.create_ui()
        
    def init_database(self):
        """Initialize SQLite database for storing invoices and products"""
        self.conn = sqlite3.connect('billing_system.db')
        self.cursor = self.conn.cursor()
        
        # Invoices table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE,
                customer_name TEXT,
                customer_phone TEXT,
                customer_address TEXT,
                invoice_date TEXT,
                subtotal REAL,
                cgst REAL,
                sgst REAL,
                igst REAL,
                total REAL,
                items TEXT
            )
        ''')
        
        # Products table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT UNIQUE,
                hsn_code TEXT,
                price REAL,
                gst_rate REAL
            )
        ''')
        
        # Company info table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS company_info (
                id INTEGER PRIMARY KEY,
                company_name TEXT,
                address TEXT,
                phone TEXT,
                email TEXT,
                gstin TEXT,
                logo_path TEXT
            )
        ''')
        
        self.conn.commit()
        
    def load_company_info(self):
        """Load company information from database"""
        self.cursor.execute("SELECT * FROM company_info WHERE id=1")
        result = self.cursor.fetchone()
        
        if result:
            return {
                'company_name': result[1],
                'address': result[2],
                'phone': result[3],
                'email': result[4],
                'gstin': result[5],
                'logo_path': result[6]
            }
        else:
            # Default values
            return {
                'company_name': 'Your Company Name',
                'address': 'Company Address, City, State - PIN',
                'phone': '+91-1234567890',
                'email': 'info@company.com',
                'gstin': '22AAAAA0000A1Z5',
                'logo_path': ''
            }
    
    def save_company_info(self):
        """Save company information to database"""
        self.cursor.execute('''
            INSERT OR REPLACE INTO company_info (id, company_name, address, phone, email, gstin, logo_path)
            VALUES (1, ?, ?, ?, ?, ?, ?)
        ''', (
            self.company_info['company_name'],
            self.company_info['address'],
            self.company_info['phone'],
            self.company_info['email'],
            self.company_info['gstin'],
            self.company_info['logo_path']
        ))
        self.conn.commit()
    
    def generate_invoice_number(self):
        """Generate unique invoice number"""
        date_str = datetime.now().strftime("%Y%m%d")
        self.cursor.execute("SELECT COUNT(*) FROM invoices WHERE invoice_date LIKE ?", (f"{datetime.now().strftime('%Y-%m-%d')}%",))
        count = self.cursor.fetchone()[0]
        return f"INV{date_str}{count+1:04d}"
    
    def create_ui(self):
        """Create the main user interface"""
        # Header
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="🏪 Professional Billing System", 
                font=("Arial", 24, "bold"), bg="#2c3e50", fg="white").pack(pady=20)
        
        # Main container
        main_container = tk.Frame(self.root, bg="#f0f0f0")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left Panel - Invoice Creation
        left_panel = tk.LabelFrame(main_container, text="📝 Create Invoice", 
                                   font=("Arial", 12, "bold"), bg="white", padx=15, pady=15)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Customer Details
        customer_frame = tk.LabelFrame(left_panel, text="Customer Details", 
                                      font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        customer_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(customer_frame, text="Invoice No:", bg="white", font=("Arial", 9)).grid(row=0, column=0, sticky="w", pady=5)
        tk.Label(customer_frame, text=self.invoice_number, bg="white", 
                font=("Arial", 9, "bold"), fg="#e74c3c").grid(row=0, column=1, sticky="w", pady=5)
        
        tk.Label(customer_frame, text="Customer Name:", bg="white", font=("Arial", 9)).grid(row=1, column=0, sticky="w", pady=5)
        self.customer_name = tk.Entry(customer_frame, width=30, font=("Arial", 9))
        self.customer_name.grid(row=1, column=1, pady=5, padx=5)
        
        tk.Label(customer_frame, text="Phone:", bg="white", font=("Arial", 9)).grid(row=2, column=0, sticky="w", pady=5)
        self.customer_phone = tk.Entry(customer_frame, width=30, font=("Arial", 9))
        self.customer_phone.grid(row=2, column=1, pady=5, padx=5)
        
        tk.Label(customer_frame, text="Address:", bg="white", font=("Arial", 9)).grid(row=3, column=0, sticky="w", pady=5)
        self.customer_address = tk.Text(customer_frame, width=30, height=3, font=("Arial", 9))
        self.customer_address.grid(row=3, column=1, pady=5, padx=5)
        
        # Product Entry
        product_frame = tk.LabelFrame(left_panel, text="Add Products", 
                                     font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        product_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(product_frame, text="Product Name:", bg="white", font=("Arial", 9)).grid(row=0, column=0, sticky="w", pady=5)
        self.product_name = ttk.Combobox(product_frame, width=28, font=("Arial", 9))
        self.product_name.grid(row=0, column=1, pady=5, padx=5)
        self.product_name.bind('<<ComboboxSelected>>', self.on_product_select)
        self.load_products()
        
        tk.Label(product_frame, text="HSN Code:", bg="white", font=("Arial", 9)).grid(row=1, column=0, sticky="w", pady=5)
        self.hsn_code = tk.Entry(product_frame, width=30, font=("Arial", 9))
        self.hsn_code.grid(row=1, column=1, pady=5, padx=5)
        
        tk.Label(product_frame, text="Quantity:", bg="white", font=("Arial", 9)).grid(row=2, column=0, sticky="w", pady=5)
        self.quantity = tk.Spinbox(product_frame, from_=1, to=1000, width=28, font=("Arial", 9))
        self.quantity.grid(row=2, column=1, pady=5, padx=5)
        
        tk.Label(product_frame, text="Price (₹):", bg="white", font=("Arial", 9)).grid(row=3, column=0, sticky="w", pady=5)
        self.price = tk.Entry(product_frame, width=30, font=("Arial", 9))
        self.price.grid(row=3, column=1, pady=5, padx=5)
        
        tk.Label(product_frame, text="GST Rate (%):", bg="white", font=("Arial", 9)).grid(row=4, column=0, sticky="w", pady=5)
        self.gst_rate = ttk.Combobox(product_frame, values=[0, 5, 12, 18, 28], width=28, font=("Arial", 9))
        self.gst_rate.set(18)
        self.gst_rate.grid(row=4, column=1, pady=5, padx=5)
        
        btn_frame = tk.Frame(product_frame, bg="white")
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        tk.Button(btn_frame, text="➕ Add Item", command=self.add_item, 
                 bg="#27ae60", fg="white", font=("Arial", 9, "bold"), 
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="💾 Save Product", command=self.save_product, 
                 bg="#3498db", fg="white", font=("Arial", 9, "bold"), 
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Right Panel - Invoice Preview
        right_panel = tk.LabelFrame(main_container, text="📋 Invoice Items", 
                                    font=("Arial", 12, "bold"), bg="white", padx=15, pady=15)
        right_panel.grid(row=0, column=1, sticky="nsew")
        
        # Items Table
        table_frame = tk.Frame(right_panel, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("Product", "HSN", "Qty", "Price", "GST%", "Amount")
        self.items_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            self.items_tree.heading(col, text=col)
            self.items_tree.column(col, width=100, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.items_tree.yview)
        self.items_tree.configure(yscrollcommand=scrollbar.set)
        
        self.items_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Delete button
        tk.Button(right_panel, text="🗑️ Remove Selected", command=self.remove_item,
                 bg="#e74c3c", fg="white", font=("Arial", 9, "bold"),
                 padx=15, pady=5, cursor="hand2").pack(pady=10)
        
        # Total Frame
        total_frame = tk.LabelFrame(right_panel, text="Invoice Summary", 
                                   font=("Arial", 10, "bold"), bg="white", padx=10, pady=10)
        total_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.subtotal_label = tk.Label(total_frame, text="Subtotal: ₹0.00", 
                                       bg="white", font=("Arial", 10))
        self.subtotal_label.pack(anchor="e")
        
        self.cgst_label = tk.Label(total_frame, text="CGST: ₹0.00", 
                                   bg="white", font=("Arial", 10))
        self.cgst_label.pack(anchor="e")
        
        self.sgst_label = tk.Label(total_frame, text="SGST: ₹0.00", 
                                   bg="white", font=("Arial", 10))
        self.sgst_label.pack(anchor="e")
        
        self.total_label = tk.Label(total_frame, text="Total: ₹0.00", 
                                    bg="white", font=("Arial", 14, "bold"), fg="#27ae60")
        self.total_label.pack(anchor="e", pady=(5, 0))
        
        # Action Buttons
        action_frame = tk.Frame(right_panel, bg="white")
        action_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Button(action_frame, text="💾 Save Invoice", command=self.save_invoice,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="🖨️ Generate PDF", command=self.generate_pdf,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="📊 Reports", command=self.show_reports,
                 bg="#9b59b6", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="⚙️ Settings", command=self.show_settings,
                 bg="#34495e", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        tk.Button(action_frame, text="🔄 New", command=self.reset_form,
                 bg="#3498db", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        main_container.grid_columnconfigure(1, weight=2)
    
    def load_products(self):
        """Load saved products into combobox"""
        self.cursor.execute("SELECT product_name FROM products")
        products = [row[0] for row in self.cursor.fetchall()]
        self.product_name['values'] = products
    
    def on_product_select(self, event):
        """Auto-fill product details when selected"""
        product = self.product_name.get()
        self.cursor.execute("SELECT hsn_code, price, gst_rate FROM products WHERE product_name=?", (product,))
        result = self.cursor.fetchone()
        if result:
            self.hsn_code.delete(0, tk.END)
            self.hsn_code.insert(0, result[0])
            self.price.delete(0, tk.END)
            self.price.insert(0, result[1])
            self.gst_rate.set(result[2])
    
    def save_product(self):
        """Save product to database for future use"""
        product = self.product_name.get()
        hsn = self.hsn_code.get()
        price = self.price.get()
        gst = self.gst_rate.get()
        
        if not all([product, hsn, price, gst]):
            messagebox.showwarning("Warning", "Please fill all product details!")
            return
        
        try:
            self.cursor.execute('''
                INSERT OR REPLACE INTO products (product_name, hsn_code, price, gst_rate)
                VALUES (?, ?, ?, ?)
            ''', (product, hsn, float(price), float(gst)))
            self.conn.commit()
            messagebox.showinfo("Success", "Product saved successfully!")
            self.load_products()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save product: {str(e)}")
    
    def add_item(self):
        """Add item to invoice"""
        try:
            product = self.product_name.get()
            hsn = self.hsn_code.get()
            qty = int(self.quantity.get())
            price = float(self.price.get())
            gst = float(self.gst_rate.get())
            
            if not all([product, hsn]):
                messagebox.showwarning("Warning", "Please fill all fields!")
                return
            
            amount = qty * price
            gst_amount = amount * (gst / 100)
            total = amount + gst_amount
            
            item = {
                'product': product,
                'hsn': hsn,
                'quantity': qty,
                'price': price,
                'gst_rate': gst,
                'amount': amount,
                'gst_amount': gst_amount,
                'total': total
            }
            
            self.items.append(item)
            self.items_tree.insert('', 'end', values=(
                product, hsn, qty, f"₹{price:.2f}", f"{gst}%", f"₹{total:.2f}"
            ))
            
            self.update_totals()
            self.clear_product_fields()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers!")
    
    def remove_item(self):
        """Remove selected item from invoice"""
        selected = self.items_tree.selection()
        if selected:
            index = self.items_tree.index(selected[0])
            self.items.pop(index)
            self.items_tree.delete(selected)
            self.update_totals()
    
    def update_totals(self):
        """Update invoice totals"""
        subtotal = sum(item['amount'] for item in self.items)
        total_gst = sum(item['gst_amount'] for item in self.items)
        cgst = total_gst / 2
        sgst = total_gst / 2
        total = subtotal + total_gst
        
        self.subtotal_label.config(text=f"Subtotal: ₹{subtotal:.2f}")
        self.cgst_label.config(text=f"CGST: ₹{cgst:.2f}")
        self.sgst_label.config(text=f"SGST: ₹{sgst:.2f}")
        self.total_label.config(text=f"Total: ₹{total:.2f}")
    
    def save_invoice(self):
        """Save invoice to database"""
        if not self.items:
            messagebox.showwarning("Warning", "Please add items to the invoice!")
            return
        
        customer = self.customer_name.get()
        if not customer:
            messagebox.showwarning("Warning", "Please enter customer name!")
            return
        
        subtotal = sum(item['amount'] for item in self.items)
        total_gst = sum(item['gst_amount'] for item in self.items)
        cgst = total_gst / 2
        sgst = total_gst / 2
        total = subtotal + total_gst
        
        try:
            self.cursor.execute('''
                INSERT INTO invoices (invoice_number, customer_name, customer_phone, 
                customer_address, invoice_date, subtotal, cgst, sgst, igst, total, items)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                self.invoice_number,
                customer,
                self.customer_phone.get(),
                self.customer_address.get("1.0", tk.END).strip(),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                subtotal,
                cgst,
                sgst,
                0,
                total,
                json.dumps(self.items)
            ))
            self.conn.commit()
            messagebox.showinfo("Success", f"Invoice {self.invoice_number} saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save invoice: {str(e)}")
    
    def generate_pdf(self):
        """Generate professional PDF invoice"""
        if not self.items:
            messagebox.showwarning("Warning", "Please add items to the invoice!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=f"{self.invoice_number}.pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        
        if not filename:
            return
        
        try:
            doc = SimpleDocTemplate(filename, pagesize=A4, topMargin=0.5*inch)
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            # Company Header
            story.append(Paragraph(self.company_info['company_name'], title_style))
            story.append(Paragraph(self.company_info['address'], styles['Normal']))
            story.append(Paragraph(f"Phone: {self.company_info['phone']} | Email: {self.company_info['email']}", styles['Normal']))
            story.append(Paragraph(f"GSTIN: {self.company_info['gstin']}", styles['Normal']))
            story.append(Spacer(1, 0.3*inch))
            
            # Invoice Info
            invoice_data = [
                ['TAX INVOICE', ''],
                ['Invoice No:', self.invoice_number],
                ['Date:', datetime.now().strftime("%d-%m-%Y")]
            ]
            invoice_table = Table(invoice_data, colWidths=[3*inch, 3*inch])
            invoice_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (1, 0), 16),
                ('SPAN', (0, 0), (1, 0)),
                ('ALIGN', (0, 0), (1, 0), 'CENTER'),
                ('BACKGROUND', (0, 0), (1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (1, 0), colors.white),
                ('BOTTOMPADDING', (0, 0), (1, 0), 12),
            ]))
            story.append(invoice_table)
            story.append(Spacer(1, 0.2*inch))
            
            # Customer Details
            story.append(Paragraph(f"<b>Bill To:</b>", styles['Heading3']))
            story.append(Paragraph(self.customer_name.get(), styles['Normal']))
            story.append(Paragraph(self.customer_phone.get(), styles['Normal']))
            story.append(Paragraph(self.customer_address.get("1.0", tk.END).strip(), styles['Normal']))
            story.append(Spacer(1, 0.3*inch))
            
            # Items Table
            table_data = [['#', 'Product', 'HSN', 'Qty', 'Price', 'GST%', 'Amount']]
            
            for i, item in enumerate(self.items, 1):
                table_data.append([
                    str(i),
                    item['product'],
                    item['hsn'],
                    str(item['quantity']),
                    f"₹{item['price']:.2f}",
                    f"{item['gst_rate']}%",
                    f"₹{item['total']:.2f}"
                ])
            
            items_table = Table(table_data, colWidths=[0.4*inch, 2*inch, 1*inch, 0.7*inch, 1*inch, 0.7*inch, 1.2*inch])
            items_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            story.append(items_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Totals
            subtotal = sum(item['amount'] for item in self.items)
            total_gst = sum(item['gst_amount'] for item in self.items)
            cgst = total_gst / 2
            sgst = total_gst / 2
            total = subtotal + total_gst
            
            totals_data = [
                ['Subtotal:', f"₹{subtotal:.2f}"],
                ['CGST:', f"₹{cgst:.2f}"],
                ['SGST:', f"₹{sgst:.2f}"],
                ['Total Amount:', f"₹{total:.2f}"]
            ]
            
            totals_table = Table(totals_data, colWidths=[4.5*inch, 2*inch])
            totals_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, -1), (-1, -1), 14),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#27ae60')),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
            ]))
            story.append(totals_table)
            
            # Footer
            story.append(Spacer(1, 0.5*inch))
            story.append(Paragraph("<b>Terms & Conditions:</b>", styles['Heading4']))
            story.append(Paragraph("1. Payment is due within 30 days", styles['Normal']))
            story.append(Paragraph("2. Goods once sold will not be taken back", styles['Normal']))
            story.append(Paragraph("3. Subject to jurisdiction only", styles['Normal']))
            
            # Build PDF
            doc.build(story)
            messagebox.showinfo("Success", f"PDF generated successfully!\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
    
    def show_reports(self):
        """Show sales reports window"""
        reports_window = tk.Toplevel(self.root)
        reports_window.title("Sales Reports")
        reports_window.geometry("900x600")
        reports_window.configure(bg="white")
        
        # Header
        tk.Label(reports_window, text="📊 Sales Reports", 
                font=("Arial", 18, "bold"), bg="white").pack(pady=20)
        
        # Date filters
        filter_frame = tk.Frame(reports_window, bg="white")
        filter_frame.pack(pady=10)
        
        tk.Label(filter_frame, text="Report Type:", bg="white", font=("Arial", 10)).pack(side=tk.LEFT, padx=5)
        
        report_type = ttk.Combobox(filter_frame, values=["Today", "This Week", "This Month", "All Time"], 
                                   state="readonly", width=15)
        report_type.set("This Month")
        report_type.pack(side=tk.LEFT, padx=5)
        
        def generate_report():
            # Clear previous data
            for item in report_tree.get_children():
                report_tree.delete(item)
            
            # Get date filter
            filter_val = report_type.get()
            today = datetime.now()
            
            if filter_val == "Today":
                date_filter = today.strftime("%Y-%m-%d")
                query = "SELECT * FROM invoices WHERE DATE(invoice_date) = ?"
                params = (date_filter,)
            elif filter_val == "This Week":
                # Last 7 days
                query = "SELECT * FROM invoices WHERE DATE(invoice_date) >= DATE('now', '-7 days')"
                params = ()
            elif filter_val == "This Month":
                month_start = today.strftime("%Y-%m-01")
                query = "SELECT * FROM invoices WHERE DATE(invoice_date) >= ?"
                params = (month_start,)
            else:  # All Time
                query = "SELECT * FROM invoices"
                params = ()
            
            self.cursor.execute(query, params)
            invoices = self.cursor.fetchall()
            
            total_sales = 0
            total_invoices = len(invoices)
            
            for invoice in invoices:
                report_tree.insert('', 'end', values=(
                    invoice[1],  # invoice_number
                    invoice[2],  # customer_name
                    invoice[5],  # invoice_date
                    f"₹{invoice[9]:.2f}"  # total
                ))
                total_sales += invoice[9]
            
            # Update summary
            summary_label.config(text=f"Total Invoices: {total_invoices} | Total Sales: ₹{total_sales:.2f}")
        
        tk.Button(filter_frame, text="📈 Generate Report", command=generate_report,
                 bg="#3498db", fg="white", font=("Arial", 9, "bold"),
                 padx=15, pady=5, cursor="hand2").pack(side=tk.LEFT, padx=10)
        
        # Reports Table
        table_frame = tk.Frame(reports_window, bg="white")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ("Invoice No", "Customer", "Date", "Amount")
        report_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        for col in columns:
            report_tree.heading(col, text=col)
            report_tree.column(col, width=200, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=report_tree.yview)
        report_tree.configure(yscrollcommand=scrollbar.set)
        
        report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Summary
        summary_label = tk.Label(reports_window, text="Total Invoices: 0 | Total Sales: ₹0.00",
                                font=("Arial", 12, "bold"), bg="white", fg="#27ae60")
        summary_label.pack(pady=10)
        
        # Export button
        def export_report():
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                initialfile=f"Sales_Report_{datetime.now().strftime('%Y%m%d')}.pdf",
                filetypes=[("PDF files", "*.pdf")]
            )
            
            if not filename:
                return
            
            try:
                doc = SimpleDocTemplate(filename, pagesize=A4)
                story = []
                styles = getSampleStyleSheet()
                
                # Title
                title_style = ParagraphStyle(
                    'ReportTitle',
                    parent=styles['Heading1'],
                    fontSize=20,
                    textColor=colors.HexColor('#2c3e50'),
                    spaceAfter=20,
                    alignment=TA_CENTER
                )
                
                story.append(Paragraph("Sales Report", title_style))
                story.append(Paragraph(f"Period: {report_type.get()}", styles['Normal']))
                story.append(Paragraph(f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}", styles['Normal']))
                story.append(Spacer(1, 0.3*inch))
                
                # Data table
                table_data = [['Invoice No', 'Customer', 'Date', 'Amount']]
                
                for item in report_tree.get_children():
                    values = report_tree.item(item)['values']
                    table_data.append(values)
                
                data_table = Table(table_data, colWidths=[1.5*inch, 2*inch, 1.5*inch, 1.5*inch])
                data_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ]))
                
                story.append(data_table)
                story.append(Spacer(1, 0.3*inch))
                story.append(Paragraph(summary_label.cget("text"), styles['Heading3']))
                
                doc.build(story)
                messagebox.showinfo("Success", "Report exported successfully!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export report: {str(e)}")
        
        tk.Button(reports_window, text="📥 Export to PDF", command=export_report,
                 bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").pack(pady=10)
        
        # Generate initial report
        generate_report()
    
    def show_settings(self):
        """Show settings window to edit company information"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Company Settings")
        settings_window.geometry("500x500")
        settings_window.configure(bg="white")
        
        # Header
        tk.Label(settings_window, text="⚙️ Company Settings", 
                font=("Arial", 18, "bold"), bg="white").pack(pady=20)
        
        # Settings Form
        form_frame = tk.Frame(settings_window, bg="white")
        form_frame.pack(padx=40, pady=20, fill=tk.BOTH, expand=True)
        
        tk.Label(form_frame, text="Company Name:", bg="white", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=10)
        company_name_entry = tk.Entry(form_frame, width=40, font=("Arial", 10))
        company_name_entry.insert(0, self.company_info['company_name'])
        company_name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Address:", bg="white", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=10)
        address_entry = tk.Entry(form_frame, width=40, font=("Arial", 10))
        address_entry.insert(0, self.company_info['address'])
        address_entry.grid(row=1, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Phone:", bg="white", font=("Arial", 10)).grid(row=2, column=0, sticky="w", pady=10)
        phone_entry = tk.Entry(form_frame, width=40, font=("Arial", 10))
        phone_entry.insert(0, self.company_info['phone'])
        phone_entry.grid(row=2, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="Email:", bg="white", font=("Arial", 10)).grid(row=3, column=0, sticky="w", pady=10)
        email_entry = tk.Entry(form_frame, width=40, font=("Arial", 10))
        email_entry.insert(0, self.company_info['email'])
        email_entry.grid(row=3, column=1, pady=10, padx=10)
        
        tk.Label(form_frame, text="GSTIN:", bg="white", font=("Arial", 10)).grid(row=4, column=0, sticky="w", pady=10)
        gstin_entry = tk.Entry(form_frame, width=40, font=("Arial", 10))
        gstin_entry.insert(0, self.company_info['gstin'])
        gstin_entry.grid(row=4, column=1, pady=10, padx=10)
        
        def save_settings():
            self.company_info['company_name'] = company_name_entry.get()
            self.company_info['address'] = address_entry.get()
            self.company_info['phone'] = phone_entry.get()
            self.company_info['email'] = email_entry.get()
            self.company_info['gstin'] = gstin_entry.get()
            
            self.save_company_info()
            messagebox.showinfo("Success", "Settings saved successfully!")
            settings_window.destroy()
        
        # Save Button
        tk.Button(form_frame, text="💾 Save Settings", command=save_settings,
                 bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                 padx=20, pady=8, cursor="hand2").grid(row=5, column=0, columnspan=2, pady=20)
    
    def clear_product_fields(self):
        """Clear product entry fields"""
        self.product_name.set('')
        self.hsn_code.delete(0, tk.END)
        self.quantity.delete(0, tk.END)
        self.quantity.insert(0, '1')
        self.price.delete(0, tk.END)
        self.gst_rate.set(18)
    
    def reset_form(self):
        """Reset the entire form for new invoice"""
        # Clear customer details
        self.customer_name.delete(0, tk.END)
        self.customer_phone.delete(0, tk.END)
        self.customer_address.delete("1.0", tk.END)
        
        # Clear items
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        self.items = []
        
        # Clear product fields
        self.clear_product_fields()
        
        # Update totals
        self.update_totals()
        
        # Generate new invoice number
        self.invoice_number = self.generate_invoice_number()
        
        messagebox.showinfo("Success", "Form reset! Ready for new invoice.")
    
    def __del__(self):
        """Close database connection"""
        if hasattr(self, 'conn'):
            self.conn.close()


def main():
    root = tk.Tk()
    app = BillingSystem(root)
    root.mainloop()


if __name__ == "__main__":
    main()