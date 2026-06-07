from django.contrib.auth import authenticate, login
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.shortcuts import render, redirect
from .db import get_connection
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.http import HttpResponse
from openpyxl import Workbook


import csv
import openpyxl

@csrf_exempt
def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, "login.html")





# Create your views here.
@never_cache
@login_required(login_url='login') 
def collection_form(request):

    if request.method == "POST":
        print(request.POST)
        print("payment_mode_id =", request.POST.get('payment_mode_id'))

        receipt_no = request.POST['receipt_no']
        collection_date = request.POST['collection_date']
        customer_name = request.POST['customer_name']
        mobile_no = request.POST['mobile_no']
        dept_id = request.POST['dept_id']
        service_id = request.POST['service_id']
        amount = request.POST['amount']
        # payment_mode_id = request.POST['payment_mode_id']
        payment_mode_id = request.POST.get('payment_mode_id')
           
        upi_reference = request.POST['upi_reference']
        remarks = request.POST['remarks']

        entered_by = 1

        conn = get_connection()
        cursor = conn.cursor()
        # Duplicate receipt_no check
        cursor.execute(
            "SELECT COUNT(*) FROM collection_transaction WHERE receipt_no = %s",
             (receipt_no,)
        )
        count = cursor.fetchone()[0]

        if count > 0:
           cursor.close()
           conn.close()

           return render(request, 'collection_form.html', {
              'error': f'Receipt No {receipt_no} already exists.'
           })
      

        sql = """
        INSERT INTO collection_transaction
        (
            receipt_no,
            collection_date,
            customer_name,
            mobile_no,
            dept_id,
            service_id,
            amount,
            payment_mode_id,
            upi_reference,
            remarks,
            entered_by
        )
        VALUES
        (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        values = (
            receipt_no,
            collection_date,
            customer_name,
            mobile_no,
            dept_id,
            service_id,
            amount,
            payment_mode_id,
            upi_reference,
            remarks,
            entered_by
        )
        try:
           cursor.execute(sql, values)
           conn.commit()
        except Exception as e:
            cursor.close()
            conn.close()
         
            return render(request, 'collection_form.html', { 'error': str(e) })

        cursor.close()
        conn.close()

        return redirect('/collection/')

    return render(request, 'collection_form.html')


# list management


@never_cache
@login_required(login_url='login') 
def collection_list(request):
    

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    customer = request.GET.get("customer", "")
    collection_date = request.GET.get("collection_date", "")
    department = request.GET.get("department", "")
    payment_mode = request.GET.get("payment_mode", "")

    page = int(request.GET.get("page", 1))
    limit = 10
    offset = (page - 1) * limit

    sort = request.GET.get("sort", "collection_id")

    sql = """
    SELECT
        c.*,
        d.dept_name,
        s.service_name,
        p.payment_mode_name
    FROM collection_transaction c
    JOIN department_master d
        ON c.dept_id=d.dept_id
    JOIN service_master s
        ON c.service_id=s.service_id
    JOIN payment_mode_master p
        ON c.payment_mode_id=p.payment_mode_id
    WHERE 1=1
    """

    params = []

    if customer:
        sql += " AND c.customer_name LIKE %s"
        params.append(f"%{customer}%")

    if collection_date:
        sql += " AND c.collection_date=%s"
        params.append(collection_date)

    if department:
        sql += " AND c.dept_id=%s"
        params.append(department)

    if payment_mode:
        sql += " AND c.payment_mode_id=%s"
        params.append(payment_mode)

    allowed_sort = [
        "collection_id",
        "receipt_no",
        "collection_date",
        "amount"
    ]

    if sort not in allowed_sort:
        sort = "collection_id"

    sql += f" ORDER BY c.{sort} DESC"
    sql += " LIMIT %s OFFSET %s"

    params.extend([limit, offset])

    cursor.execute(sql, params)
    collections = cursor.fetchall()

    cursor.execute(
        "SELECT dept_id,dept_name FROM department_master"
    )
    departments = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(
        request,
        "collection_list.html",
        {
            "collections": collections,
            "departments": departments,
            "page": page,
            "total_pages": range(1, 11),
            "last_page": 10
        }
    )
    
    # edit or remove function



@never_cache
@login_required(login_url='login') 
def delete_collection(request, id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM collection_transaction WHERE collection_id=%s",
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect("/collection/list/")


# editing code


@never_cache
@login_required(login_url='login') 
def edit_collection(request, id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":

        customer_name = request.POST.get("customer_name")
        mobile_no = request.POST.get("mobile_no")
        amount = request.POST.get("amount")
        remarks = request.POST.get("remarks")

        sql = """
        UPDATE collection_transaction
        SET customer_name=%s,
            mobile_no=%s,
            amount=%s,
            remarks=%s
        WHERE collection_id=%s
        """

        cursor.execute(
            sql,
            (
                customer_name,
                mobile_no,
                amount,
                remarks,
                id
            )
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect("/collection/list/")

    cursor.execute(
        """
        SELECT *
        FROM collection_transaction
        WHERE collection_id=%s
        """,
        (id,)
    )

    collection = cursor.fetchone()

    cursor.close()
    conn.close()

    return render(
        request,
        "collection_form.html",
        {
            "collection": collection,
            "is_edit": True
        }
    )
    
    



@never_cache
@login_required(login_url='login') 
def report(request):
    

    conn = get_connection()
    cursor = conn.cursor()

    # Filters
    from_date = request.GET.get("from_date")
    to_date = request.GET.get("to_date")
    department = request.GET.get("department")
    payment_mode = request.GET.get("payment_mode_id")

    where = " WHERE 1=1 "
    params = []

    if from_date:
        where += " AND collection_date >= %s "
        params.append(from_date)

    if to_date:
        where += " AND collection_date <= %s "
        params.append(to_date)

    if department:
        where += " AND dept_id = %s "
        params.append(department)

    if payment_mode:
        where += " AND payment_mode_id = %s "
        params.append(payment_mode)
    # YAHAN ADD KARO
    where_join = where
    where_join = where_join.replace("dept_id", "c.dept_id")
    where_join = where_join.replace("payment_mode_id", "c.payment_mode_id")

    # ==========================
    # Summary Cards
    # ==========================

    cursor.execute(
        f"SELECT IFNULL(SUM(amount),0) FROM collection_transaction {where}",
        params
    )
    total_amount = cursor.fetchone()[0]

    cursor.execute(
        f"""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        {where}
        AND payment_mode_id=1
        """,
        params
    )
    cash_total = cursor.fetchone()[0]

    cursor.execute(
        f"""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        {where}
        AND payment_mode_id=2
        """,
        params
    )
    upi_total = cursor.fetchone()[0]

    cursor.execute(
        f"""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        {where}
        AND payment_mode_id=3
        """,
        params
    )
    cheque_total = cursor.fetchone()[0]

    cursor.execute(
        f"""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        {where}
        AND payment_mode_id=4
        """,
        params
    )
    netbanking_total = cursor.fetchone()[0]

    # ==========================
    # Department Report
    # ==========================

    cursor.execute(
        f"""
        SELECT d.dept_name, SUM(c.amount)
        FROM collection_transaction c
        JOIN department_master d
        ON c.dept_id=d.dept_id
        {where_join}
        GROUP BY d.dept_name
        """
        ,params
    )
    dept_data = cursor.fetchall()

    # ==========================
    # Service Report
    # ==========================

    cursor.execute(
        f"""
        SELECT s.service_name, SUM(c.amount)
        FROM collection_transaction c
        JOIN service_master s
        ON c.service_id=s.service_id
        {where_join}
        GROUP BY s.service_name
        """
        ,params
    )
    service_data = cursor.fetchall()

    # ==========================
    # Payment Report
    # ==========================

    cursor.execute(
        f"""
        SELECT p.payment_mode_name, SUM(c.amount)
        FROM collection_transaction c
        JOIN payment_mode_master p
        ON c.payment_mode_id=p.payment_mode_id
        {where_join}
        GROUP BY p.payment_mode_name
        """
        ,params
    )
    payment_data = cursor.fetchall()

    # ==========================
    # Monthly Report
    # ==========================

    cursor.execute(
        f"""
        SELECT DATE_FORMAT(collection_date,'%Y-%m'),
               SUM(amount)
        FROM collection_transaction
        {where}
        GROUP BY DATE_FORMAT(collection_date,'%Y-%m')
        """
        ,params
    )
    monthly_data = cursor.fetchall()

    # Department dropdown
    cursor.execute("""
        SELECT dept_id, dept_name
        FROM department_master
    """)
    departments = cursor.fetchall()

    cursor.close()
    conn.close()

    return render(request,"report.html",{
        "total_amount": total_amount,
        "cash_total": cash_total,
        "upi_total": upi_total,
        "cheque_total": cheque_total,
        "netbanking_total": netbanking_total,
        "dept_data": dept_data,
        "service_data": service_data,
        "payment_data": payment_data,
        "monthly_data": monthly_data,
        "departments": departments,
    })

 

@never_cache
@login_required(login_url='login') 
def export_csv(request):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            collection_id,
            receipt_no,
            collection_date,
            customer_name,
            mobile_no,
            amount
        FROM collection_transaction
    """)

    rows = cursor.fetchall()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="collection_report.csv"'

    writer = csv.writer(response)

    writer.writerow([
        'Collection ID',
        'Receipt No',
        'Collection Date',
        'Customer Name',
        'Mobile No',
        'Amount'
    ])

    for row in rows:
        writer.writerow(row)

    cursor.close()
    conn.close()

    return response

@never_cache
@login_required(login_url='login') 
def export_excel(request):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            collection_id,
            receipt_no,
            collection_date,
            customer_name,
            mobile_no,
            amount
        FROM collection_transaction
    """)

    rows = cursor.fetchall()

    wb = Workbook()
    ws = wb.active
    ws.title = "Collections"

    ws.append([
        'Collection ID',
        'Receipt No',
        'Collection Date',
        'Customer Name',
        'Mobile No',
        'Amount'
    ])

    for row in rows:
        ws.append(row)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="collection_report.xlsx"'
    )

    wb.save(response)

    cursor.close()
    conn.close()

    return response





@never_cache
def logout_view(request):
    logout(request)
    request.session.flush()
    return redirect('login')  # Login page par redirect 
    


@never_cache
@login_required(login_url='login')
def dashboard(request):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE collection_date = CURDATE()
    """)
    today_collection = cursor.fetchone()[0]

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE MONTH(collection_date)=MONTH(CURDATE())
        AND YEAR(collection_date)=YEAR(CURDATE())
    """)
    monthly_collection = cursor.fetchone()[0]

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE payment_mode_id=1
    """)
    cash_collection = cursor.fetchone()[0]

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE payment_mode_id=2
    """)
    upi_collection = cursor.fetchone()[0]

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE payment_mode_id=3
    """)
    cheque_collection = cursor.fetchone()[0]

    cursor.execute("""
        SELECT IFNULL(SUM(amount),0)
        FROM collection_transaction
        WHERE payment_mode_id=4
    """)
    netbanking_collection = cursor.fetchone()[0]
    cursor.execute("""
    SELECT IFNULL(SUM(amount),0)
    FROM collection_transaction
    WHERE dept_id = 1
    """)
    consulting_collection = cursor.fetchone()[0]

    cursor.execute("""
    SELECT IFNULL(SUM(amount),0)
    FROM collection_transaction
    WHERE dept_id = 2
    """)
    development_collection = cursor.fetchone()[0]

    conn.close()

    return render(request, "dashboard.html", {
        "today_collection": today_collection,
        "monthly_collection": monthly_collection,
        "consulting_collection": consulting_collection,
        "development_collection": development_collection,
        "cash_collection": cash_collection,
        "upi_collection": upi_collection,
        "cheque_collection": cheque_collection,
        "netbanking_collection": netbanking_collection,
    })
