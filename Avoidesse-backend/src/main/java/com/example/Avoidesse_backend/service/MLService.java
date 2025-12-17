package com.example.Avoidesse_backend.service;

import com.example.Avoidesse_backend.model.AggregatedSummary;
import com.example.Avoidesse_backend.repository.AggregatedSummaryRepository;
import com.example.Avoidesse_backend.webclient.MLServiceClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class MLService {

    private final MLServiceClient mlServiceClient;
    private final AggregatedSummaryRepository summaryRepository;
    private final WebSocketService webSocketService;

    @Value("${ml.service.enabled:true}")
    private boolean mlServiceEnabled;

    @Value("${ml.service.url:http://localhost:5000}")
    private String mlServiceUrl;

    public MLService(
            MLServiceClient mlServiceClient,
            AggregatedSummaryRepository summaryRepository,
            WebSocketService webSocketService) {
        this.mlServiceClient = mlServiceClient;
        this.summaryRepository = summaryRepository;
        this.webSocketService = webSocketService;
    }

    /**
     * Trigger ML prediction and save results
     * Runs every 5 minutes
     */
    @Scheduled(fixedRate = 300000) // 5 minutes
    public void runMLPrediction() {
        if (!mlServiceEnabled) {
            return;
        }

        try {
            MLServiceClient.PredictionResponse response = mlServiceClient.predictAndSave();
            
            if (response != null && response.isSuccess()) {
                // Fetch newly created summaries and broadcast via WebSocket
                List<AggregatedSummary> newSummaries = summaryRepository.findAll();
                for (AggregatedSummary summary : newSummaries) {
                    webSocketService.sendNewSummary(summary);
                }
            }
        } catch (Exception e) {
            System.err.println("ML prediction failed: " + e.getMessage());
            e.printStackTrace();
        }
    }

    /**
     * Manual trigger for ML prediction
     */
    public void triggerPrediction() {
        runMLPrediction();
    }
}

