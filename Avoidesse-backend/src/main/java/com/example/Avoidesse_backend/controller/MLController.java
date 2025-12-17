package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.service.MLService;
import com.example.Avoidesse_backend.webclient.MLServiceClient;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/ml")
@CrossOrigin(origins = "http://localhost:5173")
public class MLController {

    private final MLService mlService;
    private final MLServiceClient mlServiceClient;

    public MLController(MLService mlService, MLServiceClient mlServiceClient) {
        this.mlService = mlService;
        this.mlServiceClient = mlServiceClient;
    }

    @PostMapping("/predict")
    public ResponseEntity<ApiResponse<String>> triggerPrediction() {
        try {
            mlService.triggerPrediction();
            return ResponseEntity.ok(ApiResponse.ok("ML prediction triggered successfully"));
        } catch (Exception e) {
            return ResponseEntity.ok(ApiResponse.error("Failed to trigger prediction: " + e.getMessage()));
        }
    }

    @GetMapping("/health")
    public ResponseEntity<ApiResponse<MLServiceClient.HealthResponse>> healthCheck() {
        MLServiceClient.HealthResponse health = mlServiceClient.healthCheck();
        if (health != null) {
            return ResponseEntity.ok(ApiResponse.ok(health));
        } else {
            return ResponseEntity.ok(ApiResponse.error("ML service is not available"));
        }
    }
}

