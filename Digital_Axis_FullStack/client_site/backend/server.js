import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import pool, { initializeDatabase } from "./config/db.js";
import eventsRoutes from "./routes/events.js";
import { startSimulator, stopSimulator, getSimulatorStatus } from "./jobs/simulator.js";

dotenv.config();

const app = express();
const PORT = process.env.PORT || 4000;

// Middleware
app.use(
  cors({
    origin: ["http://localhost:5174", "http://localhost:3000"],
    credentials: true,
  })
);
app.use(express.json());

// Initialize database and start server
async function startServer() {
  try {
    // Test database connection
    const client = await pool.connect();
    console.log("✅ Database connected successfully");
    client.release();

    // Initialize database schema
    await initializeDatabase();
  } catch (err) {
    console.error("❌ Database connection error:", err.stack);
    process.exit(1);
  }
}

// Routes
app.use("/api/events", eventsRoutes);

// Simulator control routes
app.post("/api/sim/start", async (req, res) => {
  try {
    await startSimulator();
    const status = await getSimulatorStatus();
    res.json({
      success: true,
      message: "Simulator started",
      status,
    });
  } catch (error) {
    console.error("Error starting simulator:", error);
    res.status(500).json({
      error: error.message || "Failed to start simulator",
    });
  }
});

app.post("/api/sim/stop", async (req, res) => {
  try {
    await stopSimulator();
    const status = await getSimulatorStatus();
    res.json({
      success: true,
      message: "Simulator stopped",
      status,
    });
  } catch (error) {
    console.error("Error stopping simulator:", error);
    res.status(500).json({
      error: error.message || "Failed to stop simulator",
    });
  }
});

app.get("/api/sim/status", async (req, res) => {
  try {
    const status = await getSimulatorStatus();
    res.json({
      status,
    });
  } catch (error) {
    console.error("Error getting simulator status:", error);
    res.status(500).json({
      error: error.message || "Failed to get simulator status",
    });
  }
});

// Health check
app.get("/", (req, res) => {
  res.json({
    message: "Client Site Backend API",
    status: "running",
    port: PORT,
  });
});

// Start server
startServer().then(() => {
  app.listen(PORT, () => {
    console.log(`🚀 Client Site Backend running on http://localhost:${PORT}`);
  });
});

