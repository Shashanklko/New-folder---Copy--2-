package com.example.Avoidesse_backend.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Entity
@Table(name = "aggregated_summary")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class AggregatedSummary {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false)
    private String district;

    @Column(nullable = false)
    private LocalDate date;

    @Column(nullable = false)
    private Integer hospitalCaseCount;

    @Column(nullable = false)
    private Integer severeCaseCount;

    @Column(nullable = false)
    private Integer pharmaSalesCount;

    @Column(nullable = false)
    private Integer socialPostsCount;

    @Column(nullable = false)
    private Integer negativePostsCount;

    @Column(nullable = false)
    private Double outbreakRiskScore;

    @Column(nullable = false)
    private String diagnosis;

    @Column(nullable = false)
    private String alertLevel;

    @Column(nullable = false)
    private LocalDateTime createdAt;
}


