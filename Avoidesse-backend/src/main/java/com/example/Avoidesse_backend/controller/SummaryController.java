package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.model.AggregatedSummary;
import com.example.Avoidesse_backend.repository.AggregatedSummaryRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/summary")
@CrossOrigin(origins = "http://localhost:5173")
public class SummaryController {

    private final AggregatedSummaryRepository summaryRepository;

    public SummaryController(AggregatedSummaryRepository summaryRepository) {
        this.summaryRepository = summaryRepository;
    }

    /**
     * GET /api/summary
     * Returns all summary rows.
     */
    @GetMapping
    public ResponseEntity<ApiResponse<List<AggregatedSummary>>> listAll() {
        List<AggregatedSummary> all = summaryRepository.findAll();
        return ResponseEntity.ok(ApiResponse.ok(all));
    }

    /**
     * GET /api/summary/latest
     * Returns recent summaries (last 30 days) for all districts.
     * This roughly matches the frontend expectation of "latest" dataset.
     */
    @GetMapping("/latest")
    public ResponseEntity<ApiResponse<List<AggregatedSummary>>> latest() {
        LocalDate fromDate = LocalDate.now().minusDays(30);
        List<AggregatedSummary> latest = summaryRepository
                .findByDateGreaterThanEqualOrderByDateAsc(fromDate);
        return ResponseEntity.ok(ApiResponse.ok(latest));
    }

    /**
     * GET /api/summary/district/{district}
     * Time-series for a single district.
     */
    @GetMapping("/district/{district}")
    public ResponseEntity<ApiResponse<List<AggregatedSummary>>> byDistrict(
            @PathVariable("district") String district
    ) {
        List<AggregatedSummary> series =
                summaryRepository.findByDistrictOrderByDateAsc(district);
        return ResponseEntity.ok(ApiResponse.ok(series));
    }
}


