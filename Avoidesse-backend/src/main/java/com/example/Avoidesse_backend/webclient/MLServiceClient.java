package com.example.Avoidesse_backend.webclient;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import com.fasterxml.jackson.annotation.JsonProperty;
import lombok.Data;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;

@Component
public class MLServiceClient {

    private final WebClient webClient;

    public MLServiceClient(@Value("${ml.service.url:http://localhost:5000}") String mlServiceUrl) {
        this.webClient = WebClient.builder()
                .baseUrl(mlServiceUrl)
                .build();
    }

    public PredictionResponse predictAndSave() {
        try {
            return webClient.post()
                    .uri("/predict-and-save")
                    .contentType(MediaType.APPLICATION_JSON)
                    .retrieve()
                    .bodyToMono(PredictionResponse.class)
                    .block();
        } catch (Exception e) {
            System.err.println("Error calling ML service: " + e.getMessage());
            return null;
        }
    }

    public HealthResponse healthCheck() {
        try {
            return webClient.get()
                    .uri("/health")
                    .retrieve()
                    .bodyToMono(HealthResponse.class)
                    .block();
        } catch (Exception e) {
            return null;
        }
    }

    public PredictionResponse fetchCovidData(int days) {
        try {
            return webClient.post()
                    .uri("/fetch-covid-data")
                    .contentType(MediaType.APPLICATION_JSON)
                    .bodyValue("{\"days\": " + days + "}")
                    .retrieve()
                    .bodyToMono(PredictionResponse.class)
                    .block();
        } catch (Exception e) {
            System.err.println("Error calling ML service to fetch COVID data: " + e.getMessage());
            return null;
        }
    }

    public ReportResponse generateReport() {
        try {
            return webClient.get()
                    .uri("/generate-report")
                    .retrieve()
                    .bodyToMono(ReportResponse.class)
                    .block();
        } catch (Exception e) {
            System.err.println("Error generating report: " + e.getMessage());
            return null;
        }
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class PredictionResponse {
        private boolean success;
        private List<PredictionData> data;
        private int count;
        private boolean saved;
        private String error;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class PredictionData {
        private String district;
        private String date;
        private int hospitalCaseCount;
        private int severeCaseCount;
        private int pharmaSalesCount;
        private int socialPostsCount;
        private int negativePostsCount;
        private double outbreakRiskScore;
        private String alertLevel;
        private String diagnosis;
        private String explanation;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class HealthResponse {
        private String status;
        @JsonProperty("model_exists")
        private boolean modelExists;
    }

    @Data
    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class ReportResponse {
        private boolean success;
        private Object report;
        private String error;
    }
}

