package com.example.Avoidesse_backend.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

@Entity
@Table(name = "hospital_record")
@Data
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class HospitalRecord {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Integer id;

    @Column(nullable = false)
    private String patientId;

    @Column(nullable = false)
    private String district;

    private String hospitalId;
    private String doctorId;
    private String reportedBy;
    private Integer age;
    private String gender;
    private String symptoms;
    private String diagnosis;
    private String severity;
    private String outcome;

    @Column(nullable = false)
    private LocalDateTime visitDate;

    @Column(nullable = false)
    private LocalDateTime createdAt;
}


