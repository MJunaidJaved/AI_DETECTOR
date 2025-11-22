import pool from "../config/db.js";
import axios from "axios";
import dotenv from "dotenv";

dotenv.config();

const MAIN_API_URL = process.env.MAIN_API_URL || "http://localhost:5000/api/predict";
const MAIN_API_KEY = process.env.MAIN_API_KEY || "ec73c2bcfcc0b927668e75fde5a8ace9aa9073e020e8cad1b9a1d43a58e897de";

// POST /api/events - Receive event, store in DB, forward to main API
export const createEvent = async (req, res) => {
  try {
    const payload = req.body;

    // Validate required fields
    const requiredFields = [
      "network_packet_size",
      "protocol_type",
      "login_attempts",
      "session_duration",
      "encryption_used",
      "ip_reputation_score",
      "failed_logins",
      "browser_type",
      "unusual_time_access",
    ];

    for (const field of requiredFields) {
      if (payload[field] === undefined || payload[field] === null) {
        return res.status(400).json({
          error: `Missing required field: ${field}`,
        });
      }
    }

    // Insert event into database
    const insertResult = await pool.query(
      `INSERT INTO client_events (payload, forwarded, forward_status, forward_response)
       VALUES ($1, false, NULL, NULL)
       RETURNING id, timestamp`,
      [JSON.stringify(payload)]
    );

    const eventId = insertResult.rows[0].id;
    let forwardResponse = null;
    let forwardStatus = null;

    // Forward to main API
    try {
      const response = await axios.post(MAIN_API_URL, payload, {
        headers: {
          "x-api-key": MAIN_API_KEY,
          "Content-Type": "application/json",
        },
        timeout: 10000, // 10 second timeout
      });

      forwardStatus = response.status;
      forwardResponse = response.data;

      // Update event with forward response
      await pool.query(
        `UPDATE client_events 
         SET forwarded = true, forward_status = $1, forward_response = $2
         WHERE id = $3`,
        [forwardStatus, JSON.stringify(forwardResponse), eventId]
      );
    } catch (forwardError) {
      // Log forward error but don't fail the request
      forwardStatus = forwardError.response?.status || 500;
      forwardResponse = {
        error: forwardError.message,
        details: forwardError.response?.data || null,
      };

      // Update event with error
      await pool.query(
        `UPDATE client_events 
         SET forwarded = false, forward_status = $1, forward_response = $2
         WHERE id = $3`,
        [forwardStatus, JSON.stringify(forwardResponse), eventId]
      );

      console.error("Error forwarding to main API:", forwardError.message);
    }

    res.json({
      saved: true,
      eventId,
      forwardResponse,
      forwardStatus,
    });
  } catch (error) {
    console.error("Error creating event:", error);
    res.status(500).json({
      error: error.message || "Failed to create event",
    });
  }
};

// GET /api/events/recent - Get recent events
export const getRecentEvents = async (req, res) => {
  try {
    const limit = parseInt(req.query.limit) || 50;
    const result = await pool.query(
      `SELECT id, timestamp, payload, forwarded, forward_status, forward_response
       FROM client_events
       ORDER BY timestamp DESC
       LIMIT $1`,
      [limit]
    );

    res.json({
      events: result.rows,
      count: result.rows.length,
    });
  } catch (error) {
    console.error("Error fetching events:", error);
    res.status(500).json({
      error: error.message || "Failed to fetch events",
    });
  }
};



