package com.example.Avoidesse_backend.repository;

import com.example.Avoidesse_backend.model.PharmaSale;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface PharmaSaleRepository extends JpaRepository<PharmaSale, Integer> {

    List<PharmaSale> findByDistrict(String district);
}


