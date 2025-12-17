package com.example.Avoidesse_backend;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class AvoidesseBackendApplication {

	public static void main(String[] args) {
		SpringApplication.run(AvoidesseBackendApplication.class, args);
	}

}
