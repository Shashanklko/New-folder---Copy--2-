package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.webclient.MLServiceClient;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/data")
@CrossOrigin(origins = "http://localhost:5173")
public class DataController {

    private final MLServiceClient mlServiceClient;

    public DataController(MLServiceClient mlServiceClient) {
        this.mlServiceClient = mlServiceClient;
    }

    @PostMapping("/fetch-covid")
    public ResponseEntity<ApiResponse<MLServiceClient.PredictionResponse>> fetchCovidData(
            @RequestParam(name = "days", defaultValue = "30") int days
    ) {
        try {
            MLServiceClient.PredictionResponse response = mlServiceClient.fetchCovidData(days);
            if (response != null && response.isSuccess()) {
                return ResponseEntity.ok(ApiResponse.ok(response));
            } else {
                return ResponseEntity.ok(ApiResponse.error("Failed to fetch COVID data"));
            }
        } catch (Exception e) {
            return ResponseEntity.ok(ApiResponse.error("Failed to fetch COVID data: " + e.getMessage()));
        }
    }

    @GetMapping("/report")
    public ResponseEntity<ApiResponse<MLServiceClient.ReportResponse>> generateReport() {
        try {
            MLServiceClient.ReportResponse response = mlServiceClient.generateReport();
            if (response != null && response.isSuccess()) {
                return ResponseEntity.ok(ApiResponse.ok(response));
            } else {
                return ResponseEntity.ok(ApiResponse.error("Failed to generate report"));
            }
        } catch (Exception e) {
            return ResponseEntity.ok(ApiResponse.error("Failed to generate report: " + e.getMessage()));
        }
    }
}

