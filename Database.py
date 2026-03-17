import psycopg2

# ডাটাবেস কানেকশন প্যারামিটার
# আপনার pgAdmin-এ সেট করা পাসওয়ার্ডটি 'password' এর জায়গায় লিখুন
config = {
    'host': 'localhost',
    'database': 'DVDRental',  # আপনার ছবির ট্যাব অনুযায়ী ডাটাবেস নাম 'postgres' হতে পারে
    'user': 'postgres',
    'password': 'Password',
    'port': '5432'
}

try:
    # কানেকশন তৈরি করা
    connection = psycopg2.connect(**config)
    cursor = connection.cursor()

    # teacher টেবিল থেকে সব ডেটা পড়ার কুয়েরি
    query = "select first_name from actor;"
    cursor.execute(query)

    # সব ডেটা ফেচ (Fetch) করা
    rows = cursor.fetchall()

    print("--- actor Table Data ---")
    for row in rows:
        print(f"actor_id: {row[0]}, first_name: {row[1]}, last_name: {row[2]}") # ইনডেক্স অনুযায়ী কলাম প্রিন্ট

except Exception as error:
    print(f"Error: {error}")

finally:
    # কাজ শেষে কানেকশন বন্ধ করা
    if connection:
        cursor.close()
        connection.close()
        print("\nPostgreSQL connection is closed.")
