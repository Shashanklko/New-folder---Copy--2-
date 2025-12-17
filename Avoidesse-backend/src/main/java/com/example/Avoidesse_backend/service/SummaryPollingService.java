package com.example.Avoidesse_backend.service;

import com.example.Avoidesse_backend.model.AggregatedSummary;
import com.example.Avoidesse_backend.repository.AggregatedSummaryRepository;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;

@Service
public class SummaryPollingService {

    private final AggregatedSummaryRepository summaryRepository;
    private final WebSocketService webSocketService;
    private LocalDateTime lastChecked = LocalDateTime.now();

    public SummaryPollingService(
            AggregatedSummaryRepository summaryRepository,
            WebSocketService webSocketService) {
        this.summaryRepository = summaryRepository;
        this.webSocketService = webSocketService;
    }

    @Scheduled(fixedRate = 50000) // Poll every 50 seconds (matching Node.js backend)
    public void pollAndBroadcastNewSummaries() {
        try {
            List<AggregatedSummary> newSummaries = summaryRepository
                    .findByCreatedAtGreaterThanEqualOrderByCreatedAtAsc(lastChecked);

            for (AggregatedSummary summary : newSummaries) {
                webSocketService.sendNewSummary(summary);
            }

            if (!newSummaries.isEmpty()) {
                lastChecked = LocalDateTime.now();
            }
        } catch (Exception e) {
            System.err.println("Polling error: " + e.getMessage());
            e.printStackTrace();
        }
    }
}

