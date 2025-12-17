package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.model.AggregatedSummary;
import com.example.Avoidesse_backend.repository.AggregatedSummaryRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/alerts")
@CrossOrigin(origins = "http://localhost:5173")
public class AlertsController {

    private final AggregatedSummaryRepository summaryRepository;

    public AlertsController(AggregatedSummaryRepository summaryRepository) {
        this.summaryRepository = summaryRepository;
    }

    /**
     * GET /api/alerts?threshold=0.4
     * Simple alert mechanism: filter AggregatedSummary rows where outbreakRiskScore >= threshold.
     */
    @GetMapping
    public ResponseEntity<ApiResponse<List<AggregatedSummary>>> listAlerts(
            @RequestParam(name = "threshold", defaultValue = "0.4") double threshold
    ) {
        List<AggregatedSummary> all = summaryRepository.findAll();
        List<AggregatedSummary> alerts = all.stream()
                .filter(row -> row.getOutbreakRiskScore() != null
                        && row.getOutbreakRiskScore() >= threshold)
                .collect(Collectors.toList());

        return ResponseEntity.ok(ApiResponse.ok(alerts));
    }
}


