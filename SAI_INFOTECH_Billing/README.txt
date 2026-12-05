# SAI INFOTECH Premium Billing — Windows Starter Build

## Included
- Single-user Windows desktop billing app (Tkinter + SQLite)
- GST and non-GST invoices
- Default GST rate 18%; intra-state CGST/SGST and inter-state IGST
- A4, A5, 80 mm and 58 mm thermal-size PDF invoice layouts, with corrected A4/A5 item-column widths and embedded rupee font
- Automatic invoice numbering (SAI-YY-0001)
- Discount percentage field (discount deducted before GST calculation)
- Product-name suggestions while typing; saved product names and last selling rates are reused on later bills
- Direct print command to the Windows default printer
- Amount in words (Indian Rupees and Paise)
- Rupee symbol (₹) in the billing screen and PDF invoices, using an embedded Unicode font
- Company logo on A4/A5 invoices
- Optional signature and seal image selection
- Customer details, payment mode, invoice history and PDF reprint
- PDF output in Documents/SAI_INFOTECH_Invoices

## Company details prefilled
SAI INFOTECH
TC 71/2902, Sree Chithra Road, Vivekananda St, Aryasala,
Thiruvananthapuram, Kerala - 695036
Phone: 9496056605
GSTIN: 32GDEPR4446G1ZH

## Run on Windows
1. Install Python 3.11 or newer from python.org. During setup, enable "Add Python to PATH".
2. Extract this ZIP to a folder.
3. Double-click RUN_WINDOWS.bat.

## Build a standalone EXE
1. On a Windows PC with Python installed, double-click BUILD_WINDOWS.bat.
2. Wait for the build to finish.
3. The EXE will be created in `dist\SAI_INFOTECH_Billing.exe`.
4. Copy the whole `dist` output only after testing on the target PC.

## Data and backups
The local database is stored in:
`%APPDATA%\SAI_INFOTECH_Billing\billing.db`

Back up that folder regularly. This starter build is local/offline and single-user.

## Important first-build notes
- This is a functional starter version, not a GST-certified accounting package.
- Verify your GST settings, invoice numbering, tax calculations and printed layout with your accountant before issuing live invoices.
- Thermal printers vary; choose the matching 58 mm or 80 mm PDF layout and select the installed thermal printer in the PDF viewer's print dialog.
- Signature and seal image paths selected from the branding dialog are saved in the local app settings for future invoices.
- Invoice history stores invoice line items, GST rate and tax split mode so saved invoices can be reprinted with their original tax settings.

Version 4 PDF layout adjustment:
- Added extra vertical spacing between the item table and invoice totals.
- Shifted the 'For SAI INFOTECH / Authorised Signature' block further to the right.
- Adjusted signature/seal columns separately for A4 and A5 so the blocks stay within the printable page width.


Version 5 – Customer auto-fill:
- Customer directory is stored locally in the billing database.
- Enter a 10-digit mobile number to automatically load the saved customer name, address and GSTIN.
- The Find button can also be used to search a saved customer.
- Customer details are saved/updated automatically when an invoice is saved.
- Existing invoice customer details are imported into the customer directory on first launch after upgrade.
- Phone matching accepts 10-digit numbers and +91 / leading-zero formats.

Version 6 – PDF item-table header contrast fix:
- Table header labels (#, Description, Qty, Rate, Amount) now use bold white text on the navy-blue header background for clear readability.

Version 7 – signature alignment:
- The signature/seal row now spans the full printable width of A4 and A5 pages.
- 'For SAI INFOTECH / Authorised Signature' is right-aligned at the far-right printable edge.


Version 8 – company authorised signature right-edge correction:
- Rebuilt the signature area as a full printable-width layout with a dedicated right-hand company signature cell.
- The 'For SAI INFOTECH / Authorised Signature' text is right-aligned at the far-right printable edge on both A4 and A5.
- Validated the updated Python source and generated a sample A4 PDF; the company signature text ends just inside the right printable margin.
IMPORTANT UPGRADE: Fully close any already-running SAI INFOTECH Billing window before replacing/rebuilding. Extract this V8 package into a clean folder and run BUILD_WINDOWS.bat again. An already-open/old EXE will continue generating PDFs with its previous layout until it is closed and replaced.


Version 9 – signature block left/right alignment correction:
- Replaced nested signature tables with a single three-column table spanning the printable page width.
- Customer Signature now begins at the left printable margin.
- Signature underline is placed directly below the label with no oversized blank vertical gap.
- Company Seal remains in the middle.
- For SAI INFOTECH / Authorised Signature remains right-aligned at the right printable edge.
- A4 and A5 use separately sized columns.
IMPORTANT: Close all running SAI INFOTECH Billing windows and old EXE processes before rebuilding. Extract this package into a fresh folder and run BUILD_WINDOWS.bat, then launch the newly built EXE to generate PDFs with the updated layout.


Version 10 – invoice footer cleanup:
- Removed the Company Seal block from generated A4/A5 invoice PDFs.
- Centered 'Thank you for your business!' across the printable page width.
- Kept Customer Signature on the left and For SAI INFOTECH / Authorised Signature on the right.
- Preserved the rest of the billing features and the existing local database. No invoice/customer data reset is performed.
- Checked sample A4 and A5 PDF layouts; thank-you text is centered, customer signature is left aligned, and company authorisation is right aligned.
UPGRADE / RELOAD:
1. Close the running billing application completely.
2. Extract this ZIP into a NEW folder (do not overwrite the running folder).
3. Run BUILD_WINDOWS.bat and wait for the build to finish.
4. Launch the newly built EXE from the new folder.
5. Generate a fresh PDF. Old PDFs and old EXEs will not change.


Version 11 – invoice PDF text improvements:
- Replaced the item table '#' heading with 'SL NO'; item rows continue to number automatically from 1.
- Adjusted A4 and A5 first-column widths so the SL NO heading remains on one line while the table fits the printable page width.
- Made the amount-in-words value bold and slightly larger.
- Made the payment mode value bold and slightly larger (Cash, UPI, Card, Bank Transfer, etc.).
- Preserved the V10 footer layout: centered thank-you line, customer signature left, company authorisation right, and no Company Seal block.
- Existing billing data and customer records are not reset.
UPGRADE:
1. Close the billing software completely.
2. Extract this ZIP into a new folder.
3. Run BUILD_WINDOWS.bat and wait for the EXE build to complete.
4. Launch the newly built EXE and generate a new A4/A5 PDF.


Version 12 – Business Management Upgrade
========================================
Added the Business Tools menu with:

1. Stock / Inventory
   - Add or update product stock, unit, and low-stock alert level.
   - When an invoice is saved, stock is reduced automatically for matching products registered in Inventory.
   - Invoice saving is blocked if tracked stock is insufficient.
   - Products not registered in Inventory are not stock-controlled.

2. Customer Outstanding & Payments
   - Invoices using Payment Mode = Credit appear as outstanding.
   - Cash, UPI, Card, Bank Transfer and other non-credit modes are recorded as paid in full when the invoice is saved.
   - Record one or more partial payments against credit invoices.
   - Balance due is calculated automatically.

3. Sales Reports
   - Current-month invoice count, sales and GST.
   - All-time invoice count and sales.
   - Sales totals by payment mode and low-stock count.

4. Backup and Restore
   - Backup Database Now creates a ZIP containing billing.db and settings.txt.
   - Restore Database Backup validates the ZIP, makes a safety copy of the current database, then restores the selected backup.
   - Close and reopen the application after restoring.
   - Keep backups on a separate USB drive or secure cloud location.

Data migration notes:
- Existing customer, product and invoice tables are retained.
- Existing non-credit invoices are migrated as paid.
- Existing Credit invoices remain outstanding until payments are recorded.
- No test data is included in the application package.
- Inventory starts empty; add stock levels in Business Tools > Stock / Inventory before expecting stock deduction.

INSTALL / UPGRADE
1. Close the current SAI INFOTECH Billing application.
2. Extract this ZIP into a new folder.
3. Run BUILD_WINDOWS.bat and wait for the build to complete.
4. Open dist\SAI_INFOTECH_Billing.exe.
5. Check Business Tools > Stock / Inventory, Customer Outstanding & Payments, Sales Reports, and Backup Database Now.
6. Before using live stock tracking, enter your actual opening stock quantities.


Version 13 – Business Dashboard & Purchase Management
=====================================================
New Business Tools menu entries:

1. Business Dashboard
   - Today's sales and invoice count.
   - Current-month sales and invoice count.
   - Current-month and all-time purchase totals.
   - Customer outstanding balance from invoice payment records.
   - Tracked stock quantity and stock value using latest recorded unit cost.
   - Low-stock product count.
   - Dashboard figures are based on records entered in this software. Stock value is an estimate at the latest recorded unit cost and is not a profit calculation.

2. Purchase Management
   - Record purchase number, date, supplier name, supplier phone and GSTIN.
   - Record product, quantity, unit cost and payment mode.
   - Save purchase history.
   - Increase matching inventory stock automatically when a purchase is saved.
   - Add the product to the product autocomplete list and update its last recorded rate.
   - A purchase is a simple product-line entry. For a multi-product supplier invoice, enter each product as a separate purchase entry with a unique purchase number.

Database changes:
- Added purchases table and inventory unit_cost field with automatic schema migration.
- Existing invoices, customers, products, payment records and inventory quantities are preserved.
- No demo purchase data is included in the live package.

INSTALL / UPGRADE
1. Close the currently running SAI INFOTECH Billing application.
2. Make a backup using Business Tools > Backup Database Now.
3. Extract this ZIP into a NEW folder.
4. Run BUILD_WINDOWS.bat and wait for the build to complete.
5. Launch dist\SAI_INFOTECH_Billing.exe from the new folder.
6. Open Business Tools > Business Dashboard and Purchase Management.
7. Enter supplier purchases to increase stock. Verify stock in Stock / Inventory.


Version 14 – Supplier, Expense & Profit/Loss Management
======================================================
New Business Tools menu entries:

1. Supplier Management & Payments
   - Save and update supplier name, phone, GSTIN and address.
   - Suppliers already present in purchase history are imported automatically.
   - View recorded credit purchases, supplier payments and estimated balance due.
   - Record partial or full supplier payments with mode and reference/UTR.
   - Supplier balances are based on purchases marked Credit in this software and payments recorded here.

2. Business Expenses
   - Record dated expenses by category, description, amount and payment mode.
   - View all expense entries and their recorded total.

3. Profit & Loss Report (Estimate)
   - Current-month sales after invoice discounts, GST shown separately, recorded expenses and purchases.
   - Estimated cost of goods sold uses the latest unit cost stored in Inventory for each matching invoice item.
   - Items without a tracked unit cost are excluded from the estimated cost calculation.
   - Estimated operating result = sales before GST after discounts minus estimated cost of goods sold minus recorded expenses.

Database changes:
- Added suppliers, supplier_payments and expenses tables using automatic schema creation.
- Existing invoices, customers, products, inventory, purchases and payment history are retained.
- Existing suppliers are imported from purchase history. No sample data is added.

IMPORTANT ACCOUNTING LIMITATION:
This is a practical management estimate, not a statutory accounting, audited profit, GST return or tax-filing system. Cost of goods sold is not historical FIFO or weighted-average costing; it uses the latest unit cost currently saved in Inventory. Record every expense and supplier payment accurately, and verify accounts with your accountant.

INSTALL / UPGRADE
1. Close the currently running SAI INFOTECH Billing application.
2. Make a backup using Business Tools > Backup Database Now and keep it safely.
3. Extract this V14 ZIP into a NEW folder (do not overwrite V13).
4. Run BUILD_WINDOWS.bat and wait for the EXE build to complete.
5. Launch dist\SAI_INFOTECH_Billing.exe from the new folder.
6. Open Business Tools > Supplier Management & Payments, Business Expenses and Profit & Loss Report (Estimate).
7. Verify supplier balances and expense entries before relying on the reports.
