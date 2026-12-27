from datetime import date, timedelta, datetime
from database import get_connection


def authenticate_user(email, password):
    """
    Check if email and password match in database.
    Returns user data (dict) if correct, None if wrong.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE email = %s AND password = %s",
        (email, password)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return user  

def get_all_members():
    """
    Get all members from database.
    Also includes their membership plan info.
    Returns a list of member dicts.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            u.user_id,
            u.full_name,
            u.email,
            u.phone,
            u.gender,
            u.created_at,
            mp.plan_name,
            m.start_date,
            m.end_date,
            m.status AS membership_status
        FROM users u
        LEFT JOIN memberships m
            ON u.user_id = m.user_id
        LEFT JOIN membership_plans mp
            ON m.plan_id = mp.plan_id
        WHERE u.role = 'member'
        ORDER BY u.created_at DESC
    """)

    members = cursor.fetchall()

    cursor.close()
    conn.close()

    return members


def get_member_by_id(user_id):
    """
    Get one member by their ID.
    Returns member dict or None if not found.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE user_id = %s AND role = 'member'",
        (user_id,)
    )

    member = cursor.fetchone()

    cursor.close()
    conn.close()

    return member


def register_member(full_name, email, phone, gender,
                    password, plan_id, start_date,
                    end_date, amount, payment_method):
    """
    Register a new gym member.
    This function inserts into 3 tables:
      1. users       - member account
      2. memberships - membership plan + dates
      3. payments    - payment record
    Returns (True, success message) or (False, error message).
    """
    conn   = get_connection()
    cursor = conn.cursor()

    try:
        # Step 1: Insert member into users table
        cursor.execute("""
            INSERT INTO users
                (full_name, email, phone, gender, password, role)
            VALUES
                (%s, %s, %s, %s, %s, 'member')
        """, (full_name, email, phone, gender, password))

        user_id = cursor.lastrowid  # get the new user's ID

        # Step 2: Insert membership record
        cursor.execute("""
            INSERT INTO memberships
                (user_id, plan_id, start_date, end_date, status)
            VALUES
                (%s, %s, %s, %s, 'active')
        """, (user_id, plan_id, start_date, end_date))

        membership_id = cursor.lastrowid  # get the new membership ID

        # Step 3: Insert payment record (defaults to payment_type='new')
        cursor.execute("""
            INSERT INTO payments
                (user_id, membership_id, amount, payment_method, status)
            VALUES
                (%s, %s, %s, %s, 'paid')
        """, (user_id, membership_id, amount, payment_method))

        conn.commit()  # save all changes
        return True, "Member registered successfully!"

    except Exception as e:
        conn.rollback()  # undo all changes if error
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def update_member(user_id, full_name, email, phone, gender):
    """
    Update member information.
    Returns (True, success message) or (False, error message).
    """
    conn   = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE users
            SET full_name = %s,
                email     = %s,
                phone     = %s,
                gender    = %s
            WHERE user_id = %s
        """, (full_name, email, phone, gender, user_id))

        conn.commit()
        return True, "Member updated successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def delete_member(user_id):
    """
    Delete a member by ID.
    Returns (True, success message) or (False, error message).
    """
    conn   = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM users WHERE user_id = %s AND role = 'member'",
            (user_id,)
        )

        conn.commit()
        return True, "Member deleted successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def get_all_plans():
    """
    Get all membership plans from database.
    Returns list of plans (Basic, Standard, Premium).
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM membership_plans ORDER BY price"
    )

    plans = cursor.fetchall()

    cursor.close()
    conn.close()

    return plans



def get_member_profile(user_id):
    """
    Get full profile for member dashboard.
    Includes plan details and days remaining.
    Returns profile dict or None if not found.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            u.full_name,
            u.email,
            u.phone,
            u.gender,
            mp.plan_name,
            mp.price,
            mp.benefits,
            m.start_date,
            m.end_date,
            m.status            AS membership_status,
            DATEDIFF(m.end_date, CURDATE()) AS days_remaining
        FROM users u
        LEFT JOIN memberships m
            ON u.user_id = m.user_id
        LEFT JOIN membership_plans mp
            ON m.plan_id = mp.plan_id
        WHERE u.user_id = %s
        ORDER BY m.end_date DESC
        LIMIT 1
    """, (user_id,))

    profile = cursor.fetchone()

    cursor.close()
    conn.close()

    return profile



def get_dashboard_stats():
    """
    Get numbers for the stat cards
    on the admin dashboard.
    Returns a dict with the values.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    stats  = {}

    # Total members registered
    cursor.execute(
        "SELECT COUNT(*) AS total FROM users WHERE role = 'member'"
    )
    stats["total_members"] = cursor.fetchone()["total"]

    # Active memberships
    cursor.execute(
        "SELECT COUNT(*) AS active FROM memberships WHERE status = 'active'"
    )
    stats["active_memberships"] = cursor.fetchone()["active"]

    # Memberships expiring within 7 days
    cursor.execute("""
        SELECT COUNT(*) AS expiring
        FROM memberships
        WHERE status = 'active'
        AND DATEDIFF(end_date, CURDATE()) BETWEEN 0 AND 7
    """)
    stats["expiring_soon"] = cursor.fetchone()["expiring"]

    # Total revenue collected
    cursor.execute(
        "SELECT COALESCE(SUM(amount), 0) AS revenue FROM payments WHERE status = 'paid'"
    )
    stats["total_revenue"] = float(cursor.fetchone()["revenue"])

    cursor.close()
    conn.close()

    return stats


def get_payment_history(user_id):
    """Get all payments made by one member (used in member dashboard)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            payment_id,
            amount,
            payment_date,
            payment_method,
            status
        FROM payments
        WHERE user_id = %s
        ORDER BY payment_date DESC
    """

    cursor.execute(query, (user_id,))
    payments = cursor.fetchall()

    cursor.close()
    conn.close()

    return payments


def get_all_payments():
    """Get every payment in the system (used in admin Payment Record screen)."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT
            p.payment_id,
            u.full_name,
            p.membership_id,
            p.amount,
            p.payment_date,
            p.payment_method,
            p.status
        FROM payments p
        JOIN users u
            ON p.user_id = u.user_id
        ORDER BY p.payment_date DESC
    """

    cursor.execute(query)
    payments = cursor.fetchall()

    cursor.close()
    conn.close()

    return payments


# ================================================================
# MEMBERSHIP PLANS — CRUD (admin can add a plan / change a plan)
# ================================================================

def add_membership_plan(plan_name, price, duration, benefits):
    """
    Add a new membership plan.
    duration = number of months the plan covers.
    Returns (True, message) or (False, message).
    """
    conn   = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO membership_plans (plan_name, price, duration, benefits)
            VALUES (%s, %s, %s, %s)
        """, (plan_name, price, duration, benefits))

        conn.commit()
        return True, "Membership plan added successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def update_membership_plan(plan_id, plan_name, price, duration, benefits):
    """
    Update (change) an existing membership plan.
    Returns (True, message) or (False, message).
    """
    conn   = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE membership_plans
            SET plan_name = %s,
                price     = %s,
                duration  = %s,
                benefits  = %s
            WHERE plan_id = %s
        """, (plan_name, price, duration, benefits, plan_id))

        conn.commit()
        return True, "Membership plan updated successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def delete_membership_plan(plan_id):
    """
    Delete a membership plan.
    Blocked if members currently use this plan, so we check first
    and return a friendly message instead of a raw SQL error.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COUNT(*) AS cnt FROM memberships WHERE plan_id = %s",
            (plan_id,)
        )
        in_use = cursor.fetchone()["cnt"]

        if in_use > 0:
            return False, f"Cannot delete: {in_use} member(s) are currently on this plan."

        cursor.execute(
            "DELETE FROM membership_plans WHERE plan_id = %s",
            (plan_id,)
        )
        conn.commit()
        return True, "Membership plan deleted successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


# ================================================================
# RENEW MEMBERSHIP
# ================================================================

def renew_membership(user_id, plan_id, payment_method):
    """
    Renew (or restart) a member's membership.
      - If the current membership is still active, the new period
        starts right when the current one ends (no days lost).
      - If it has already expired, the new period starts today.
    Logs a payment row with payment_type='renewal' so admin can
    see a history of who renewed.
    Returns (True, message) or (False, message).
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Find the member's most recent membership row (if any)
        cursor.execute("""
            SELECT membership_id, end_date
            FROM memberships
            WHERE user_id = %s
            ORDER BY end_date DESC
            LIMIT 1
        """, (user_id,))
        current = cursor.fetchone()

        cursor.execute(
            "SELECT * FROM membership_plans WHERE plan_id = %s",
            (plan_id,)
        )
        plan = cursor.fetchone()

        if not plan:
            return False, "Selected plan was not found."

        today = date.today()

        if current and current["end_date"] and current["end_date"] >= today:
            new_start = current["end_date"]      # extend from current expiry
        else:
            new_start = today                     # restart from today

        new_end = new_start + timedelta(days=30 * plan["duration"])

        if current:
            cursor.execute("""
                UPDATE memberships
                SET plan_id    = %s,
                    start_date = %s,
                    end_date   = %s,
                    status     = 'active'
                WHERE membership_id = %s
            """, (plan_id, new_start, new_end, current["membership_id"]))
            membership_id = current["membership_id"]
        else:
            cursor.execute("""
                INSERT INTO memberships (user_id, plan_id, start_date, end_date, status)
                VALUES (%s, %s, %s, %s, 'active')
            """, (user_id, plan_id, new_start, new_end))
            membership_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO payments
                (user_id, membership_id, amount, payment_method, status, payment_type)
            VALUES
                (%s, %s, %s, %s, 'paid', 'renewal')
        """, (user_id, membership_id, float(plan["price"]), payment_method))

        conn.commit()
        return True, f"Membership renewed! New expiry date: {new_end}"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def get_renewal_history():
    """
    Get every renewal payment ever made (admin view: 'who renewed').
    Returns a list of dicts.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            p.payment_id,
            u.user_id,
            u.full_name,
            u.email,
            mp.plan_name,
            p.amount,
            p.payment_date,
            p.payment_method,
            m.start_date AS new_start_date,
            m.end_date   AS new_end_date
        FROM payments p
        JOIN users u
            ON p.user_id = u.user_id
        LEFT JOIN memberships m
            ON p.membership_id = m.membership_id
        LEFT JOIN membership_plans mp
            ON m.plan_id = mp.plan_id
        WHERE p.payment_type = 'renewal'
        ORDER BY p.payment_date DESC
    """)

    history = cursor.fetchall()

    cursor.close()
    conn.close()

    return history


# ================================================================
# ATTENDANCE
# ================================================================

def mark_attendance(user_id):
    """
    Check a member in right now (uses your `attendance` table's
    single `check_in` DATETIME column, which defaults to NOW()).
    Prevents marking the same member present twice in one day.
    Returns (True, message) or (False, message).
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT attendance_id FROM attendance
            WHERE user_id = %s AND DATE(check_in) = CURDATE()
        """, (user_id,))

        if cursor.fetchone():
            return False, "This member has already checked in today."

        cursor.execute(
            "INSERT INTO attendance (user_id) VALUES (%s)",
            (user_id,)
        )

        conn.commit()
        return True, "Attendance marked successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


def get_all_attendance(search_query=None, date_filter=None):
    """
    Get attendance records (admin view: 'who attended').
    Optional filters:
      search_query -> filter by member name/email
      date_filter   -> filter by one specific date (a date object)
    Each record's "check_in" is a full datetime; split it in the UI
    with .strftime(...) if you need the date and time separately.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    query  = """
        SELECT
            a.attendance_id,
            u.user_id,
            u.full_name,
            u.email,
            a.check_in
        FROM attendance a
        JOIN users u
            ON a.user_id = u.user_id
        WHERE 1=1
    """
    params = []

    if search_query:
        query += " AND (u.full_name LIKE %s OR u.email LIKE %s)"
        like = f"%{search_query}%"
        params.extend([like, like])

    if date_filter:
        query += " AND DATE(a.check_in) = %s"
        params.append(date_filter)

    query += " ORDER BY a.check_in DESC"

    cursor.execute(query, tuple(params))
    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return records


def get_attendance_by_member(user_id):
    """Get attendance history for one member (used in member dashboard)."""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT attendance_id, check_in
        FROM attendance
        WHERE user_id = %s
        ORDER BY check_in DESC
    """, (user_id,))

    records = cursor.fetchall()

    cursor.close()
    conn.close()

    return records


def get_today_attendance_count():
    """How many members have checked in today (used on admin dashboard)."""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT COUNT(*) AS cnt FROM attendance WHERE DATE(check_in) = CURDATE()"
    )
    count = cursor.fetchone()["cnt"]

    cursor.close()
    conn.close()

    return count


def search_active_members(query=""):
    """
    Search members with an active membership by name/email.
    Used on the Attendance screen to pick who is checking in.
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT u.user_id, u.full_name, u.email
        FROM users u
        JOIN memberships m
            ON u.user_id = m.user_id
        WHERE u.role = 'member' AND m.status = 'active'
    """
    params = []

    if query:
        sql += " AND (u.full_name LIKE %s OR u.email LIKE %s)"
        like = f"%{query}%"
        params.extend([like, like])

    sql += " GROUP BY u.user_id ORDER BY u.full_name"

    cursor.execute(sql, tuple(params))
    members = cursor.fetchall()

    cursor.close()
    conn.close()

    return members