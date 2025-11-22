import express from "express";
import { createEvent, getRecentEvents } from "../controllers/eventsController.js";

const router = express.Router();

// POST /api/events - Create new event
router.post("/", createEvent);

// GET /api/events/recent - Get recent events
router.get("/recent", getRecentEvents);

export default router;



