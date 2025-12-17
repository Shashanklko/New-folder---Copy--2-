package com.example.Avoidesse_backend.controller;

import com.example.Avoidesse_backend.api.ApiResponse;
import com.example.Avoidesse_backend.model.PharmaSale;
import com.example.Avoidesse_backend.repository.PharmaSaleRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/pharma")
@CrossOrigin(origins = "http://localhost:5173")
public class PharmaController {

    private final PharmaSaleRepository pharmaRepository;

    public PharmaController(PharmaSaleRepository pharmaRepository) {
        this.pharmaRepository = pharmaRepository;
    }

    @GetMapping
    public ResponseEntity<ApiResponse<List<PharmaSale>>> list() {
        List<PharmaSale> all = pharmaRepository.findAll();
        return ResponseEntity.ok(ApiResponse.ok(all));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<PharmaSale>> create(
            @RequestBody PharmaSale sale
    ) {
        PharmaSale saved = pharmaRepository.save(sale);
        return ResponseEntity.ok(ApiResponse.ok(saved));
    }
}


