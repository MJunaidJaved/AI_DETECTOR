import pool from "../config/db.js";
import axios from "axios";
import dotenv from "dotenv";

dotenv.config();

const CLIENT_API_URL = process.env.CLIENT_API_URL || "http://localhost:4000/api/events";
const INTERVAL_MS = parseInt(process.env.SIMULATOR_INTERVAL_MS) || 5000;

let simulatorInterval = null;

// Generate random but realistic event data
function generateRandomEvent() {
  const protocolTypes = ["TCP", "UDP", "ICMP"];
  const encryptionTypes = ["AES", "DES", null];
  const browserTypes = ["Chrome", "Firefox", "IE", "Opera", null];

  return {
    network_packet_size: Math.floor(Math.random() * 1500) + 64, // 64-1564 bytes
    protocol_type: protocolTypes[Math.floor(Math.random() * protocolTypes.length)],
    login_attempts: Math.floor(Math.random() * 10) + 1,
    session_duration: Math.random() * 3600, // 0-3600 seconds
    encryption_used: encryptionTypes[Math.floor(Math.random() * encryptionTypes.length)],
    ip_reputation_score: Math.random(), // 0-1
    failed_logins: Math.floor(Math.random() * 5),
    browser_type: browserTypes[Math.floor(Math.random() * browserTypes.length)],
    unusual_time_access: Math.random() > 0.7 ? 1 : 0, // 30% chance of unusual time
  };
}

// Send event to client API
async function sendEvent() {
  try {
    const event = generateRandomEvent();
    const response = await axios.post(CLIENT_API_URL, event, {
      headers: {
        "Content-Type": "application/json",
      },
    });
    console.log(`[Simulator] Event sent: ${response.data.eventId}`);
  } catch (error) {
    console.error("[Simulator] Error sending event:", error.message);
  }
}

// Start simulator
export async function startSimulator() {
  if (simulatorInterval) {
    console.log("[Simulator] Already running");
    return;
  }

  try {
    // Update database status
    await pool.query(
      `UPDATE simulator_status 
       SET running = true, started_at = now()
       WHERE id = (SELECT id FROM simulator_status LIMIT 1)`
    );

    // Start interval
    simulatorInterval = setInterval(sendEvent, INTERVAL_MS);
    console.log(`[Simulator] Started (interval: ${INTERVAL_MS}ms)`);

    // Send first event immediately
    await sendEvent();
  } catch (error) {
    console.error("[Simulator] Error starting:", error);
    throw error;
  }
}

// Stop simulator
export async function stopSimulator() {
  if (!simulatorInterval) {
    console.log("[Simulator] Not running");
    return;
  }

  try {
    clearInterval(simulatorInterval);
    simulatorInterval = null;

    // Update database status
    await pool.query(
      `UPDATE simulator_status 
       SET running = false
       WHERE id = (SELECT id FROM simulator_status LIMIT 1)`
    );

    console.log("[Simulator] Stopped");
  } catch (error) {
    console.error("[Simulator] Error stopping:", error);
    throw error;
  }
}

// Get simulator status
export async function getSimulatorStatus() {
  try {
    const result = await pool.query(
      "SELECT running, started_at FROM simulator_status LIMIT 1"
    );
    return result.rows[0] || { running: false, started_at: null };
  } catch (error) {
    console.error("[Simulator] Error getting status:", error);
    return { running: false, started_at: null };
  }
}



