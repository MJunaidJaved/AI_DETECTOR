import pkg from "pg";
const { Pool } = pkg;

const pool = new Pool({
  user: "postgres",
  host: "localhost",
  database: "client_site_db",
  password: "1234",
  port: 5432,
});

// Initialize database schema (run once at startup)
export async function initializeDatabase() {
  const client = await pool.connect();
  try {
    // Create tables if they don't exist
    await client.query(`
      CREATE TABLE IF NOT EXISTS client_events (
        id SERIAL PRIMARY KEY,
        timestamp TIMESTAMP DEFAULT now(),
        payload JSONB,
        forwarded BOOLEAN DEFAULT FALSE,
        forward_status INTEGER NULL,
        forward_response JSONB NULL
      );
    `);

    await client.query(`
      CREATE TABLE IF NOT EXISTS simulator_status (
        id SERIAL PRIMARY KEY,
        running BOOLEAN DEFAULT FALSE,
        started_at TIMESTAMP NULL
      );
    `);

    // Initialize simulator_status if empty
    const statusCheck = await client.query("SELECT COUNT(*) FROM simulator_status");
    if (parseInt(statusCheck.rows[0].count) === 0) {
      await client.query(`
        INSERT INTO simulator_status (running, started_at) 
        VALUES (false, NULL);
      `);
    }

    console.log("✅ Database schema initialized");
  } catch (error) {
    console.error("❌ Error setting up database schema:", error);
    throw error;
  } finally {
    client.release();
  }
}

export default pool;

