package com.example.Avoidesse_backend.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "pharma_sale")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class PharmaSale {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false)
    private String pharmacyId;

    @Column(nullable = false)
    private String district;

    @Column(nullable = false)
    private String medicine;

    private String diagnosis;

    @Column(nullable = false)
    private Integer qtySold;

    @Column(nullable = false)
    private Double price;

    private String pharmacyType;

    @Column(nullable = false)
    private LocalDateTime saleDate;

    @Column(nullable = false)
    private LocalDateTime createdAt;
}


