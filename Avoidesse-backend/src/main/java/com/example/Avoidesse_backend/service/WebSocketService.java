package com.example.Avoidesse_backend.service;

import com.example.Avoidesse_backend.model.AggregatedSummary;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;

@Service
public class WebSocketService {

    private final SimpMessagingTemplate messagingTemplate;

    public WebSocketService(SimpMessagingTemplate messagingTemplate) {
        this.messagingTemplate = messagingTemplate;
    }

    public void sendNewSummary(AggregatedSummary summary) {
        messagingTemplate.convertAndSend("/topic/new-summary", summary);
    }

    public void sendSummaryUpdate(AggregatedSummary summary) {
        messagingTemplate.convertAndSend("/topic/summary-update", summary);
    }
}

