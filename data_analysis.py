import duckdb

conn = duckdb.connect('wikipedia_events.db')

print("\n--- Average Edit Size by Wiki ---")
avg_by_wiki = conn.execute("""
    SELECT wiki, 
           COUNT(*) as edits,
           ROUND(AVG(length_change), 2) as avg_size,
           SUM(length_change) as total_bytes
    FROM wikipedia_events
    GROUP BY wiki
    ORDER BY avg_size DESC
""").fetchall()

for row in avg_by_wiki:
    print(f"{row[0]:10} - Edits: {row[1]:5} | Avg: {row[2]:8} bytes | Total: {row[3]:,}")

print("\n--- Wiki Activity (Highest Activity First) ---")
activity = conn.execute("""
    SELECT wiki,
           COUNT(*) as edit_count,
           COUNT(DISTINCT user) as unique_users,
           ROUND(COUNT(*) / CAST(COUNT(DISTINCT user) AS FLOAT), 2) as edits_per_user
    FROM wikipedia_events
    GROUP BY wiki
    ORDER BY edit_count DESC
""").fetchall()

for row in activity:
    print(f"{row[0]:10} - {row[1]:6} edits | {row[2]:4} users | {row[3]} edits/user")

conn.close()