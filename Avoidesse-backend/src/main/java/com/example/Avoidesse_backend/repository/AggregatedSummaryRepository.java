package com.example.Avoidesse_backend.repository;

import com.example.Avoidesse_backend.model.AggregatedSummary;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface AggregatedSummaryRepository extends JpaRepository<AggregatedSummary, Integer> {

    List<AggregatedSummary> findByDistrictOrderByDateAsc(String district);

    List<AggregatedSummary> findByDateGreaterThanEqualOrderByDateAsc(LocalDate date);

    List<AggregatedSummary> findByCreatedAtGreaterThanEqualOrderByCreatedAtAsc(LocalDateTime createdAt);
}


