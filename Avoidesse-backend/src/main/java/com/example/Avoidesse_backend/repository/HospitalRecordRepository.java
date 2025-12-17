package com.example.Avoidesse_backend.repository;

import com.example.Avoidesse_backend.model.HospitalRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface HospitalRecordRepository extends JpaRepository<HospitalRecord, Integer> {

    List<HospitalRecord> findByDistrict(String district);
}


